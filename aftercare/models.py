"""
Phiếu chỉnh sửa & hậu mãi (dịch vụ 03 của NCT Tailor).

- Gắn với khách hàng; có thể gắn đơn may gốc và / hoặc yêu cầu dịch vụ gốc
  (phải cùng khách hàng).
- Phí: "Chờ xác nhận" → nhân viên xác nhận "Miễn phí" hoặc "Có phí" (số tiền > 0);
  lưu người xác nhận và thời gian.
- Không đụng tới kho vải: nếu cần vải, dùng phiếu xuất kho thủ công như cũ.
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class AlterationTicket(models.Model):
    STATUS_RECEIVED = "received"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_READY = "ready"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (STATUS_RECEIVED, "Đã tiếp nhận"),
        (STATUS_IN_PROGRESS, "Đang chỉnh sửa"),
        (STATUS_READY, "Chờ khách nhận"),
        (STATUS_DELIVERED, "Đã trả khách"),
        (STATUS_CANCELLED, "Đã hủy"),
    ]
    TRANSITIONS = {
        STATUS_RECEIVED: [STATUS_IN_PROGRESS, STATUS_CANCELLED],
        STATUS_IN_PROGRESS: [STATUS_READY, STATUS_CANCELLED],
        STATUS_READY: [STATUS_DELIVERED],
        STATUS_DELIVERED: [],
        STATUS_CANCELLED: [],
    }

    FEE_PENDING = "pending"
    FEE_FREE = "free"
    FEE_PAID = "paid"
    FEE_CHOICES = [
        (FEE_PENDING, "Chờ xác nhận phí"),
        (FEE_FREE, "Miễn phí"),
        (FEE_PAID, "Có phí"),
    ]

    customer = models.ForeignKey("backoffice.Customer", on_delete=models.PROTECT,
                                 related_name="alteration_tickets", verbose_name="Khách hàng")
    tailoring_order = models.ForeignKey("orders.TailoringOrder", on_delete=models.PROTECT, null=True, blank=True,
                                        related_name="alteration_tickets", verbose_name="Đơn may gốc")
    service_request = models.ForeignKey("backoffice.ServiceRequest", on_delete=models.PROTECT, null=True, blank=True,
                                        related_name="alteration_tickets", verbose_name="Yêu cầu dịch vụ")
    garment = models.CharField("Món đồ", max_length=200, help_text="Ví dụ: Áo vest xám, quần âu navy")
    work = models.TextField("Nội dung chỉnh sửa", help_text="Ví dụ: lên lai quần 2 cm, bóp eo áo 1.5 cm")
    item_count = models.PositiveIntegerField("Số món", default=1, validators=[MinValueValidator(1)])
    received_date = models.DateField("Ngày nhận đồ", default=timezone.localdate)
    due_date = models.DateField("Ngày hẹn trả", null=True, blank=True)
    status = models.CharField("Trạng thái", max_length=20, choices=STATUS_CHOICES, default=STATUS_RECEIVED)
    fee_type = models.CharField("Phí", max_length=10, choices=FEE_CHOICES, default=FEE_PENDING)
    fee_amount = models.DecimalField("Số tiền (VNĐ)", max_digits=12, decimal_places=0, default=0,
                                     validators=[MinValueValidator(0)])
    fee_note = models.CharField("Ghi chú phí", max_length=255, blank=True,
                                help_text="Ví dụ: bảo hành trong 3 tháng sau khi giao đơn may.")
    fee_confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                                         related_name="+", verbose_name="Người xác nhận phí")
    fee_confirmed_by_name = models.CharField(max_length=150, blank=True)
    fee_confirmed_at = models.DateTimeField("Thời điểm xác nhận phí", null=True, blank=True)
    delivered_at = models.DateTimeField("Thời điểm trả khách", null=True, blank=True)
    staff_notes = models.TextField("Ghi chú nội bộ", blank=True)
    created_by_name = models.CharField("Người tạo", max_length=150, blank=True)
    created_at = models.DateTimeField("Ngày tạo", auto_now_add=True)
    updated_at = models.DateTimeField("Cập nhật lần cuối", auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        verbose_name = "Phiếu chỉnh sửa"
        verbose_name_plural = "Phiếu chỉnh sửa & hậu mãi"
        constraints = [
            models.CheckConstraint(
                condition=(models.Q(fee_type="paid", fee_amount__gt=0)
                           | (~models.Q(fee_type="paid") & models.Q(fee_amount=0))),
                name="alteration_fee_matches_type",
            ),
        ]

    def __str__(self):
        return f"{self.code} - {self.garment}"

    @property
    def code(self):
        return f"CS{self.pk:05d}" if self.pk else "Chưa có mã"

    @property
    def is_open(self):
        return bool(self.TRANSITIONS.get(self.status))

    def next_statuses(self):
        labels = dict(self.STATUS_CHOICES)
        return [(s, labels[s]) for s in self.TRANSITIONS.get(self.status, [])]

    def clean(self):
        super().clean()
        errors = {}
        if self.tailoring_order_id and self.customer_id and self.tailoring_order.customer_id != self.customer_id:
            errors["tailoring_order"] = "Đơn may gốc phải thuộc đúng khách hàng."
        if self.service_request_id and self.customer_id and self.service_request.customer_id != self.customer_id:
            errors["service_request"] = "Yêu cầu dịch vụ phải thuộc đúng khách hàng."
        if self.due_date and self.received_date and self.due_date < self.received_date:
            errors["due_date"] = "Ngày hẹn trả không được trước ngày nhận đồ."
        if errors:
            raise ValidationError(errors)
