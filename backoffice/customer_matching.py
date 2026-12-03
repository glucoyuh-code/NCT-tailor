"""
Gợi ý hồ sơ khách hàng có thể trùng.

Không bao giờ tự gộp: hàm chỉ trả danh sách để nhân viên xem và tự quyết định
(liên kết lịch hẹn với hồ sơ có sẵn, hoặc chuyển yêu cầu sang hồ sơ cũ).
"""

from .models import Customer
from config.crypto import phone_index


def phone_digits(phone):
    return "".join(ch for ch in (phone or "") if ch.isdigit())


def _same_number(a, b):
    """So 9 chữ số cuối để 0905… và +84 905… được coi là cùng một số."""
    a, b = phone_digits(a), phone_digits(b)
    return len(a) >= 9 and len(b) >= 9 and a[-9:] == b[-9:]


def same_phone_customers(phone, exclude=None):
    tail = phone_digits(phone)[-9:]
    if len(tail) < 9:
        return []
    # SĐT mã hóa AES-256: tra bằng chỉ mục mù (9 số cuối), rồi so lại chính xác trong Python.
    candidates = Customer.objects.filter(phone_index=phone_index(phone)).order_by("created_at")
    if exclude is not None:
        candidates = candidates.exclude(pk=exclude.pk)
    return [c for c in candidates if _same_number(c.phone, phone)]


def is_empty_intake(customer):
    """Hồ sơ không còn yêu cầu, lịch hẹn, số đo hay ghi chú — xóa được an toàn."""
    measurements = (
        customer.shoulder, customer.chest, customer.waist,
        customer.sleeve_length, customer.shirt_length,
    )
    return (
        not customer.service_requests.exists()
        and not customer.appointments.exists()
        and all(m is None for m in measurements)
        and not customer.notes.strip()
    )
