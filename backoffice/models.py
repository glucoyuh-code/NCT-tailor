
from django.db import models
from django.core.validators import MinValueValidator

from config.fields import EncryptedCharField, EncryptedDecimalField, EncryptedJSONField, PhoneIndexField


class Customer(models.Model):
    full_name = models.CharField("Họ và tên", max_length=150)
    # SĐT và số đo được mã hóa AES-256 trong CSDL (config/fields.py); tra cứu SĐT qua phone_index.
    phone = EncryptedCharField("Số điện thoại", max_length=20)
    phone_index = PhoneIndexField()
    email = models.EmailField("Email", blank=True)
    address = models.CharField("Địa chỉ", max_length=255, blank=True)

    shoulder = EncryptedDecimalField(
        "Rộng vai (cm)",
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    chest = EncryptedDecimalField(
        "Vòng ngực (cm)",
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    waist = EncryptedDecimalField(
        "Vòng eo (cm)",
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    sleeve_length = EncryptedDecimalField(
        "Dài tay (cm)",
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    shirt_length = EncryptedDecimalField(
        "Dài áo (cm)",
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )

    notes = models.TextField("Ghi chú", blank=True)
    created_at = models.DateTimeField("Ngày tạo", auto_now_add=True)

    # Tài khoản website của khách (nhân viên xác nhận liên kết với hồ sơ cũ).
    account = models.ForeignKey(
        "accounts.CustomerAccount",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="customers",
        verbose_name="Tài khoản website",
    )

    @property
    def customer_code(self):
        if self.pk is None:
            return "Chưa có mã"
        return f"KH{self.pk:05d}"

    def __str__(self):
        return self.full_name

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Khách hàng"
        verbose_name_plural = "Khách hàng"


class ServiceRequest(models.Model):
    # 3 dịch vụ chính của NCT Tailor (+ "Dịch vụ khác" cho nhân viên).
    # Bespoke là một phương pháp bên trong May đo cá nhân.
    ACTIVE_SERVICE_CHOICES = [
        ("personal", "May đo cá nhân"),
        ("corporate", "May đo theo nhóm"),
        ("alteration", "Chỉnh sửa & hậu mãi"),
        ("other", "Dịch vụ khác"),
    ]
    # Giữ để hiển thị đúng các yêu cầu cũ; không nhận yêu cầu mới.
    LEGACY_SERVICE_CHOICES = [
        ("rental", "Thuê trang phục (đã ngừng)"),
    ]
    SERVICE_CHOICES = ACTIVE_SERVICE_CHOICES + LEGACY_SERVICE_CHOICES

    STATUS_CHOICES = [
        ("pending", "Chờ xác nhận"),
        ("confirmed", "Đã xác nhận"),
        ("processing", "Đang xử lý"),
        ("completed", "Hoàn thành"),
        ("cancelled", "Đã hủy"),
    ]

    SOURCE_CHOICES = [
        ("website", "Khách gửi từ website"),
        ("staff", "Nhân viên tạo"),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name="service_requests",
        verbose_name="Khách hàng",
    )

    service_type = models.CharField(
        "Loại dịch vụ",
        max_length=30,
        choices=SERVICE_CHOICES,
    )

    product_name = models.CharField(
        "Sản phẩm / Trang phục quan tâm",
        max_length=200,
        blank=True,
    )

    preferred_date = models.DateField(
        "Ngày hẹn mong muốn",
        null=True,
        blank=True,
    )

    preferred_time = models.TimeField(
        "Giờ hẹn mong muốn",
        null=True,
        blank=True,
    )

    description = models.TextField(
        "Mô tả yêu cầu",
        blank=True,
    )

    submitted_measurements = EncryptedJSONField(
        "Số đo khách gửi",
        default=dict,
        blank=True,
    )

    service_details = models.JSONField(
        "Chi tiết theo dịch vụ",
        default=list,
        blank=True,
        help_text="Các lựa chọn riêng của từng dịch vụ, dạng [{label, value}].",
    )

    measurements_verified = models.BooleanField(
        "Đã xác minh số đo",
        default=False,
    )

    source = models.CharField(
        "Nguồn yêu cầu",
        max_length=20,
        choices=SOURCE_CHOICES,
        default="staff",
    )

    status = models.CharField(
        "Trạng thái",
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )

    staff_notes = models.TextField(
        "Ghi chú nội bộ",
        blank=True,
    )

    created_at = models.DateTimeField(
        "Ngày gửi yêu cầu",
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        "Cập nhật lần cuối",
        auto_now=True,
    )

    # Nhãn và đơn vị của các số đo khách có thể gửi (theo thứ tự hiển thị).
    MEASUREMENT_FIELDS = [
        ("height", "Chiều cao", "cm"),
        ("weight", "Cân nặng", "kg"),
        ("neck", "Vòng cổ", "cm"),
        ("shoulder", "Rộng vai", "cm"),
        ("chest", "Vòng ngực", "cm"),
        ("waist", "Vòng eo", "cm"),
        ("hip", "Vòng mông", "cm"),
        ("sleeve_length", "Dài tay", "cm"),
        ("shirt_length", "Dài áo", "cm"),
        ("trouser_length", "Dài quần", "cm"),
    ]

    @property
    def measurement_items(self):
        """Danh sách (nhãn, giá trị, đơn vị) của số đo khách gửi, bỏ ô trống."""
        data = self.submitted_measurements or {}
        return [
            {"key": key, "label": label, "value": data[key], "unit": unit}
            for key, label, unit in self.MEASUREMENT_FIELDS
            if data.get(key) not in (None, "")
        ]

    @property
    def request_code(self):
        if self.pk is None:
            return "Chưa có mã"
        return f"YC{self.pk:05d}"

    def __str__(self):
        return f"{self.request_code} - {self.customer.full_name}"

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Yêu cầu dịch vụ"
        verbose_name_plural = "Yêu cầu dịch vụ"
