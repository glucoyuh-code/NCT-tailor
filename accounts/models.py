"""
Tài khoản khách hàng trên website.

- Mỗi tài khoản là một User KHÔNG phải nhân viên (is_staff=False) + CustomerAccount
  giữ số điện thoại đăng nhập (đã chuẩn hóa, không trùng).
- Liên kết với hồ sơ khách (backoffice.Customer) qua Customer.account:
  * hồ sơ khách tạo ra khi khách đã đăng nhập → tự gắn;
  * hồ sơ cũ (trước khi có tài khoản) → nhân viên xác nhận rồi mới gắn
    (chưa có SMS để xác minh số điện thoại).
"""

import re

from django.conf import settings
from django.db import models

from config.fields import EncryptedCharField, PhoneIndexField


def canonical_phone(value):
    """'+84 905 123 456' / '84905123456' / '0905.123.456' → '0905123456'."""
    digits = re.sub(r"\D", "", str(value or ""))
    if digits.startswith("84") and len(digits) >= 11:
        digits = "0" + digits[2:]
    return digits


class CustomerAccount(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customer_account")
    # Mã hóa AES-256; không trùng SĐT được bảo đảm bằng phone_index (unique).
    phone = EncryptedCharField("Số điện thoại đăng nhập", max_length=15)
    phone_index = PhoneIndexField(unique=True, db_index=False)
    address = models.CharField("Địa chỉ", max_length=255, blank=True)
    must_change_password = models.BooleanField("Phải đổi mật khẩu khi đăng nhập", default=False)
    created_at = models.DateTimeField("Ngày đăng ký", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Tài khoản khách hàng"
        verbose_name_plural = "Tài khoản khách hàng"

    def __str__(self):
        return f"{self.display_name} · {self.phone}"

    @property
    def display_name(self):
        return self.user.first_name or self.phone

    def save(self, *args, **kwargs):
        self.phone = canonical_phone(self.phone)
        super().save(*args, **kwargs)
