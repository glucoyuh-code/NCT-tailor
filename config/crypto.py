"""
Mã hóa dữ liệu nhạy cảm trong CSDL: AES-256-GCM cho số điện thoại và số đo khách hàng.

- Khóa 256 bit đọc từ biến môi trường FIELD_ENCRYPTION_KEY (base64 của 32 byte).
  Tạo khóa mới:  python manage.py shell -c "from config.crypto import new_key; print(new_key())"
  Chưa đặt biến → dùng khóa suy ra từ SECRET_KEY (CHỈ dành cho máy dev / bản demo).
- Mỗi giá trị được mã hóa với nonce ngẫu nhiên 96 bit, lưu dạng "aes256gcm$<base64(nonce|ciphertext|tag)>".
  GCM có xác thực: dữ liệu bị sửa trong CSDL sẽ không giải mã được (báo lỗi, không trả rác).
- Vì bản mã luôn khác nhau, không thể WHERE phone = '...'. Để tra cứu theo SĐT, mỗi bảng lưu thêm
  "chỉ mục mù" phone_index = HMAC-SHA256(khóa phụ, 9 số cuối của SĐT) — so khớp được nhưng không lộ số.
"""

import base64
import hashlib
import hmac
import os
import re
from functools import lru_cache

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

PREFIX = "aes256gcm$"
NONCE_BYTES = 12


def new_key():
    """Sinh một khóa AES-256 mới (để đặt vào FIELD_ENCRYPTION_KEY)."""
    return base64.urlsafe_b64encode(os.urandom(32)).decode()


@lru_cache(maxsize=4)
def _keys(raw_key, secret_key):
    if raw_key:
        try:
            key = base64.urlsafe_b64decode(raw_key + "=" * (-len(raw_key) % 4))
        except (ValueError, TypeError) as exc:
            raise ImproperlyConfigured("FIELD_ENCRYPTION_KEY không phải chuỗi base64 hợp lệ.") from exc
        if len(key) != 32:
            raise ImproperlyConfigured("FIELD_ENCRYPTION_KEY phải là 32 byte (AES-256).")
    else:
        key = hashlib.sha256(("nct-field-encryption:" + secret_key).encode()).digest()
    index_key = hmac.new(key, b"nct-phone-blind-index", hashlib.sha256).digest()
    return AESGCM(key), index_key


def _current():
    return _keys(getattr(settings, "FIELD_ENCRYPTION_KEY", "") or "", settings.SECRET_KEY)


def is_encrypted(value):
    return isinstance(value, str) and value.startswith(PREFIX)


def encrypt(text):
    if text is None:
        return None
    aes, _ = _current()
    nonce = os.urandom(NONCE_BYTES)
    data = aes.encrypt(nonce, str(text).encode("utf-8"), None)
    return PREFIX + base64.b64encode(nonce + data).decode("ascii")


def decrypt(value):
    """Giải mã; giá trị chưa mã hóa (dữ liệu cũ trước khi chuyển đổi) được trả nguyên."""
    if not is_encrypted(value):
        return value
    aes, _ = _current()
    raw = base64.b64decode(value[len(PREFIX):])
    return aes.decrypt(raw[:NONCE_BYTES], raw[NONCE_BYTES:], None).decode("utf-8")


def phone_digits(value):
    """9 số cuối của SĐT: '0905 123 456', '+84905123456', '84905123456' cho cùng kết quả."""
    digits = re.sub(r"\D", "", str(value or ""))
    return digits[-9:]


def phone_index(value):
    """Chỉ mục mù của SĐT (rỗng nếu không có chữ số nào)."""
    digits = phone_digits(value)
    if not digits:
        return ""
    _, index_key = _current()
    return hmac.new(index_key, digits.encode(), hashlib.sha256).hexdigest()


def phone_query(keyword, field="phone_index"):
    """
    Điều kiện tìm theo SĐT cho ô tìm kiếm trong Admin: chỉ khớp khi gõ đủ số (≥ 9 chữ số),
    vì SĐT đã mã hóa nên không tìm theo một phần số được. Trả về None nếu từ khóa không phải SĐT.
    """
    from django.db.models import Q

    if len(phone_digits(keyword)) < 9:
        return None
    return Q(**{field: phone_index(keyword)})


def phone_match(keyword, field="phone_index"):
    """Như phone_query nhưng luôn trả về Q (không khớp gì khi từ khóa không phải SĐT) để ghép bằng |."""
    from django.db.models import Q

    return phone_query(keyword, field) or Q(pk__in=[])
