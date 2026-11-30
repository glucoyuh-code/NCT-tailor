"""Dữ liệu lưu trong database của app pages: lịch hẹn tư vấn tại cửa hàng."""

from django.db import models
from django.db.models import Q


class Booking(models.Model):
    """
    Một lịch hẹn đến cửa hàng tư vấn / đo (chưa phải đơn hàng).

    Mỗi (ngày, khung giờ) chỉ có một lịch đang hiệu lực; lịch đã hủy trả lại
    khung giờ cho người khác. Lịch có thể gắn với hồ sơ khách (Customer) và
    với yêu cầu dịch vụ online (ServiceRequest) — cả hai đều không bắt buộc.
    """

    STATUS_CHOICES = [
        ("booked", "Chờ xác nhận"),
        ("confirmed", "Đã xác nhận"),
        ("visited", "Khách đã đến"),
        ("no_show", "Khách không đến"),
        ("cancelled", "Đã hủy"),
    ]

    SOURCE_CHOICES = [
        ("website", "Khách đặt trên website"),
        ("staff", "Nhân viên tạo"),
    ]

    date = models.DateField("Ngày")
    time = models.CharField("Khung giờ", max_length=5)  # "09:00"
    service = models.CharField("Dịch vụ", max_length=32)
    people = models.PositiveSmallIntegerField("Số người", default=1)
    name = models.CharField("Họ tên", max_length=120)
    phone = models.CharField("Số điện thoại", max_length=32)
    email = models.EmailField("Email", blank=True)
    note = models.TextField("Ghi chú", blank=True)
    created_at = models.DateTimeField("Tạo lúc", auto_now_add=True)

    # --- Quản lý (thêm sau, mọi cột đều có giá trị mặc định / cho phép trống)
    status = models.CharField(
        "Trạng thái", max_length=20, choices=STATUS_CHOICES, default="booked",
    )
    source = models.CharField(
        "Nguồn", max_length=20, choices=SOURCE_CHOICES, default="website",
    )
    customer = models.ForeignKey(
        "backoffice.Customer",
        verbose_name="Hồ sơ khách hàng",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="appointments",
    )
    service_request = models.ForeignKey(
        "backoffice.ServiceRequest",
        verbose_name="Yêu cầu dịch vụ liên quan",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="appointments",
    )
    staff_notes = models.TextField("Ghi chú nội bộ", blank=True)
    updated_at = models.DateTimeField("Cập nhật lúc", auto_now=True)

    class Meta:
        ordering = ["date", "time"]
        verbose_name = "Lịch hẹn"
        verbose_name_plural = "Lịch hẹn"
        constraints = [
            models.UniqueConstraint(
                fields=["date", "time"],
                condition=~Q(status="cancelled"),
                name="unique_active_booking_slot",
            ),
        ]

    def __str__(self):
        return f"{self.date:%d/%m/%Y} {self.time} – {self.name}"

    @property
    def code(self):
        return f"LH{self.pk:05d}" if self.pk else "Chưa có mã"

    @property
    def service_label(self):
        from .content import BOOKING_SERVICES, LEGACY_BOOKING_SERVICES

        return dict(BOOKING_SERVICES + LEGACY_BOOKING_SERVICES).get(self.service, self.service)

    @property
    def is_active(self):
        return self.status != "cancelled"
