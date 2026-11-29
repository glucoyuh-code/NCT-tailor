"""Dữ liệu lưu trong database. Hiện chỉ có lịch hẹn."""

from django.db import models


class Booking(models.Model):
    """Một lượt đặt lịch. Mỗi (ngày, khung giờ) chỉ có một lượt."""

    date = models.DateField("Ngày")
    time = models.CharField("Khung giờ", max_length=5)  # "09:00"
    service = models.CharField("Dịch vụ", max_length=32)
    people = models.PositiveSmallIntegerField("Số người", default=1)
    name = models.CharField("Họ tên", max_length=120)
    phone = models.CharField("Số điện thoại", max_length=32)
    email = models.EmailField("Email", blank=True)
    note = models.TextField("Ghi chú", blank=True)
    created_at = models.DateTimeField("Tạo lúc", auto_now_add=True)

    class Meta:
        ordering = ["date", "time"]
        verbose_name = "Lịch hẹn"
        verbose_name_plural = "Lịch hẹn"
        constraints = [
            models.UniqueConstraint(fields=["date", "time"], name="unique_booking_slot"),
        ]

    def __str__(self):
        return f"{self.date:%d/%m/%Y} {self.time} – {self.name}"
