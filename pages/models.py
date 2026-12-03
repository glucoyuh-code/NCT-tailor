"""Dữ liệu lưu trong database của app pages: lịch hẹn tư vấn tại cửa hàng."""

from django.db import models

from config.fields import EncryptedCharField, PhoneIndexField


def booking_slot_key(date, time, status):
    return None if status == "cancelled" else f"{date:%Y-%m-%d} {time}"


class BookingQuerySet(models.QuerySet):
    def update(self, **kwargs):
        """Cập nhật hàng loạt (bỏ qua save()) vẫn giữ đúng khóa khung giờ slot_key."""
        if not {"date", "time", "status"} & kwargs.keys():
            return super().update(**kwargs)
        if kwargs.get("status") == "cancelled":
            return super().update(slot_key=None, **kwargs)
        pks = list(self.values_list("pk", flat=True))
        count = super().update(**kwargs)
        for b in self.model.objects.filter(pk__in=pks):
            self.model.objects.filter(pk=b.pk).update(slot_key=booking_slot_key(b.date, b.time, b.status))
        return count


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
    phone = EncryptedCharField("Số điện thoại", max_length=32)
    phone_index = PhoneIndexField()
    # Khóa khung giờ (Slot Locking): "YYYY-MM-DD HH:MM" khi lịch còn hiệu lực, NULL khi đã hủy.
    # Cột UNIQUE → CSDL (SQLite/MySQL) từ chối mọi lịch thứ hai cùng khung, kể cả khi hai người bấm cùng lúc.
    slot_key = models.CharField("Khóa khung giờ", max_length=20, null=True, blank=True, unique=True, editable=False)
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
    # Tài khoản website của khách đặt lịch (khi đã đăng nhập).
    account = models.ForeignKey(
        "accounts.CustomerAccount",
        verbose_name="Tài khoản website",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="bookings",
    )
    staff_notes = models.TextField("Ghi chú nội bộ", blank=True)
    updated_at = models.DateTimeField("Cập nhật lúc", auto_now=True)

    objects = BookingQuerySet.as_manager()

    class Meta:
        ordering = ["date", "time"]
        verbose_name = "Lịch hẹn"
        verbose_name_plural = "Lịch hẹn"

    def save(self, *args, **kwargs):
        self.slot_key = booking_slot_key(self.date, self.time, self.status)
        update_fields = kwargs.get("update_fields")
        if update_fields is not None and {"date", "time", "status"} & set(update_fields):
            kwargs["update_fields"] = set(update_fields) | {"slot_key"}
        super().save(*args, **kwargs)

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


class SiteSettings(models.Model):
    """
    Thông tin cửa hàng hiển thị trên website (header, footer, menu, chatbot).
    Chỉ có một bản ghi; Quản lý sửa ở Admin → Cài đặt. Giá trị mặc định là thông tin
    website đang hiển thị trước khi có trang Cài đặt.
    """

    store_name = models.CharField("Tên cửa hàng", max_length=100, default="NCT Tailor")
    street = models.CharField("Địa chỉ", max_length=200, default="334 Hải Phòng")
    city = models.CharField("Thành phố", max_length=100, default="Đà Nẵng, Việt Nam")
    visit_note = models.CharField("Ghi chú tiếp khách", max_length=200, default="Tiếp khách theo lịch hẹn")
    phone = models.CharField("Số điện thoại công khai", max_length=20, blank=True,
                             help_text="Để trống nếu chưa công bố. Chatbot chỉ đưa số này khi đã nhập.")
    email = models.EmailField("Email công khai", blank=True)
    opening_hours = models.CharField("Giờ mở cửa", max_length=200, blank=True,
                                     help_text="Ví dụ: 9:00–19:00, Thứ Hai – Chủ nhật")
    instagram_url = models.URLField("Instagram", blank=True)
    facebook_url = models.URLField("Facebook", blank=True)
    tiktok_url = models.URLField("TikTok", blank=True)
    youtube_url = models.URLField("YouTube", blank=True)
    updated_at = models.DateTimeField("Cập nhật lần cuối", auto_now=True)
    updated_by_name = models.CharField("Người cập nhật", max_length=150, blank=True)

    class Meta:
        verbose_name = "Cài đặt cửa hàng"
        verbose_name_plural = "Cài đặt cửa hàng"

    def __str__(self):
        return "Cài đặt cửa hàng"

    def save(self, *args, **kwargs):
        self.pk = 1   # luôn chỉ một bản ghi
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj = cls.objects.filter(pk=1).first()
        return obj or cls(pk=1)

    def as_store(self):
        return {"name": self.store_name, "street": self.street, "city": self.city, "visits": self.visit_note,
                "phone": self.phone, "email": self.email, "hours": self.opening_hours}

    def social_links(self):
        return [
            {"name": "Instagram", "icon": "instagram", "url": self.instagram_url},
            {"name": "Facebook", "icon": "facebook", "url": self.facebook_url},
            {"name": "TikTok", "icon": "tiktok", "url": self.tiktok_url},
            {"name": "YouTube", "icon": "youtube", "url": self.youtube_url},
        ]
