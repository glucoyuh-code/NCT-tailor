
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from backoffice.models import Customer, ServiceRequest
from config.fields import EncryptedJSONField


class TailoringOrder(models.Model):
    """Đơn may chính thức của NCT Tailor."""

    STAGE_CHOICES = [
        ("received", "01 - Tiếp nhận đơn"),
        ("measurement", "02 - Lấy số đo & thiết kế"),
        ("cutting", "03 - Đang cắt may"),
        ("fitting", "04 - Chờ thử đồ"),
        ("adjustment", "05 - Đang chỉnh sửa"),
        ("completed", "06 - Hoàn thành"),
    ]

    STATUS_CHOICES = [
        ("active", "Đang thực hiện"),
        ("delivered", "Đã bàn giao"),
        ("cancelled", "Đã hủy"),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="tailoring_orders",
        verbose_name="Khách hàng",
    )

    service_request = models.ForeignKey(
        ServiceRequest,
        on_delete=models.PROTECT,
        related_name="tailoring_orders",
        verbose_name="Yêu cầu dịch vụ liên quan",
        null=True,
        blank=True,
    )

    stage = models.CharField(
        "Giai đoạn may",
        max_length=30,
        choices=STAGE_CHOICES,
        default="received",
    )

    status = models.CharField(
        "Trạng thái đơn",
        max_length=20,
        choices=STATUS_CHOICES,
        default="active",
    )

    measurement_snapshot = EncryptedJSONField(
        "Số đo sử dụng cho đơn",
        default=dict,
        blank=True,
    )

    design_notes = models.TextField(
        "Yêu cầu thiết kế",
        blank=True,
    )

    expected_delivery_date = models.DateField(
        "Ngày dự kiến bàn giao",
        null=True,
        blank=True,
    )

    actual_delivery_date = models.DateField(
        "Ngày bàn giao thực tế",
        null=True,
        blank=True,
    )

    discount = models.DecimalField(
        "Giảm giá (VNĐ)",
        max_digits=13,
        decimal_places=0,
        default=0,
        validators=[MinValueValidator(0)],
    )

    staff_notes = models.TextField(
        "Ghi chú nội bộ",
        blank=True,
    )

    created_at = models.DateTimeField(
        "Ngày tạo đơn",
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        "Cập nhật lần cuối",
        auto_now=True,
    )

    @property
    def order_code(self):
        if self.pk is None:
            return "Chưa có mã"
        return f"DH{self.pk:05d}"

    def progress_steps(self):
        """Danh sách công đoạn cho khách xem: [{label, done, current}]."""
        values = [v for v, _ in self.STAGE_CHOICES]
        current = values.index(self.stage) if self.stage in values else 0
        return [
            {"label": label.split(" - ", 1)[-1], "done": i < current, "current": i == current}
            for i, (_, label) in enumerate(self.STAGE_CHOICES)
        ]

    @property
    def next_stage(self):
        """Công đoạn kế tiếp (value, label) hoặc None nếu đã ở bước cuối / đơn không còn thực hiện."""
        if self.status != "active":
            return None
        values = [v for v, _ in self.STAGE_CHOICES]
        if self.stage not in values or self.stage == values[-1]:
            return None
        return self.STAGE_CHOICES[values.index(self.stage) + 1]

    @property
    def subtotal(self):
        if not self.pk:
            return Decimal("0")

        return sum(
            (item.line_total for item in self.items.all()),
            Decimal("0"),
        )

    @property
    def total_amount(self):
        return max(
            self.subtotal - self.discount,
            Decimal("0"),
        )

    def clean(self):
        super().clean()

        if self.service_request_id and self.customer_id:
            if self.service_request.customer_id != self.customer_id:
                raise ValidationError({
                    "service_request": (
                        "Yêu cầu dịch vụ phải thuộc đúng khách hàng "
                        "của đơn may."
                    )
                })

        if self.actual_delivery_date and self.status != "delivered":
            raise ValidationError({
                "actual_delivery_date": (
                    "Chỉ nhập ngày bàn giao thực tế khi "
                    "trạng thái là Đã bàn giao."
                )
            })

        if self.status == "delivered" and self.stage != "completed":
            raise ValidationError({
                "status": (
                    "Đơn phải hoàn thành giai đoạn may "
                    "trước khi bàn giao."
                )
            })

    def __str__(self):
        if self.customer_id:
            return f"{self.order_code} - {self.customer.full_name}"
        return self.order_code

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Đơn may"
        verbose_name_plural = "Đơn may"


class TailoringOrderItem(models.Model):
    """Một sản phẩm/trang phục trong đơn may."""

    PRODUCT_CHOICES = [
        ("suit", "Bộ Suit"),
        ("jacket", "Áo Vest / Blazer"),
        ("shirt", "Áo sơ mi"),
        ("trousers", "Quần âu"),
        ("waistcoat", "Áo Gile"),
        ("other", "Trang phục khác"),
    ]

    order = models.ForeignKey(
        TailoringOrder,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Đơn may",
    )

    product_type = models.CharField(
        "Loại trang phục",
        max_length=30,
        choices=PRODUCT_CHOICES,
    )

    description = models.CharField(
        "Mô tả trang phục",
        max_length=255,
        blank=True,
    )

    fabric_name = models.CharField(
        "Chất liệu / Tên vải",
        max_length=200,
        blank=True,
    )

    # Vải trong kho dự kiến dùng (không tự trừ kho — xuất kho thủ công có gắn đơn).
    fabric = models.ForeignKey(
        "inventory.Fabric",
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name="Vải trong kho",
        null=True,
        blank=True,
    )

    quantity = models.PositiveIntegerField(
        "Số lượng",
        default=1,
        validators=[MinValueValidator(1)],
    )

    unit_price = models.DecimalField(
        "Đơn giá (VNĐ)",
        max_digits=13,
        decimal_places=0,
        default=0,
        validators=[MinValueValidator(0)],
    )

    notes = models.TextField(
        "Ghi chú sản phẩm",
        blank=True,
    )

    @property
    def line_total(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return (
            f"{self.get_product_type_display()} "
            f"x {self.quantity}"
        )

    class Meta:
        verbose_name = "Chi tiết trang phục"
        verbose_name_plural = "Chi tiết trang phục"
