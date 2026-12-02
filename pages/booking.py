"""
Đặt lịch: kiểm tra khung giờ trống, đề xuất khung gần nhất, tạo lịch hẹn.

Quy tắc: mỗi (ngày, khung giờ) nhận một lịch đang hiệu lực (lịch đã hủy trả lại
khung giờ). Khung giờ và dịch vụ cấu hình trong pages/content.py.

Dùng chung cho form khách (/appointment/, API booking_check / booking_create)
và trang Quản lý lịch hẹn trong Admin (backoffice/appointments.py).
"""

import datetime as dt

from django.db import IntegrityError
from django.utils import timezone

from . import content
from .models import Booking

SERVICE_NAMES = dict(content.BOOKING_SERVICES)


def _slot_datetime(day, time_str):
    hour, minute = (int(x) for x in time_str.split(":"))
    return timezone.make_aware(dt.datetime.combine(day, dt.time(hour, minute)))


def is_past(day, time_str):
    return _slot_datetime(day, time_str) <= timezone.now()


def active_bookings():
    """Lịch đang giữ khung giờ (mọi trạng thái trừ đã hủy)."""
    return Booking.objects.exclude(status="cancelled")


def is_taken(day, time_str, exclude_pk=None):
    qs = active_bookings().filter(date=day, time=time_str)
    if exclude_pk:
        qs = qs.exclude(pk=exclude_pk)
    return qs.exists()


def is_free(day, time_str, exclude_pk=None):
    return not is_past(day, time_str) and not is_taken(day, time_str, exclude_pk)


def day_slots(day, exclude_pk=None):
    """Tình trạng từng khung giờ trong ngày (cho ô chọn giờ ở Admin)."""
    taken = dict(
        active_bookings().filter(date=day).exclude(pk=exclude_pk or 0).values_list("time", "name")
    )
    return [
        {"time": slot, "past": is_past(day, slot), "taken": slot in taken, "by": taken.get(slot, "")}
        for slot in content.BOOKING_SLOTS
    ]


def nearest_free(day, time_str, limit=4, days=7):
    """Các khung trống gần thời điểm khách muốn nhất (trong ±`days` ngày, không lấy giờ đã qua)."""
    wanted = _slot_datetime(day, time_str)
    first = max(day - dt.timedelta(days=days), timezone.localdate())
    last = day + dt.timedelta(days=days)
    taken = set(
        active_bookings().filter(date__gte=first, date__lte=last).values_list("date", "time")
    )
    candidates = []
    current = first
    while current <= last:
        for slot in content.BOOKING_SLOTS:
            if (current, slot) in taken or (current == day and slot == time_str):
                continue
            when = _slot_datetime(current, slot)
            if when <= timezone.now():
                continue
            candidates.append((abs(when - wanted), when, current, slot))
        current += dt.timedelta(days=1)
    candidates.sort(key=lambda c: (c[0], c[1]))
    picked = sorted(candidates[:limit], key=lambda c: c[1])
    return [{"date": c[2].isoformat(), "time": c[3], "label": label(c[2], c[3])} for c in picked]


WEEKDAYS = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]


def label(day, time_str):
    return f"{time_str}, {WEEKDAYS[day.weekday()]} {day:%d/%m/%Y}"


def validate_request(data):
    """Kiểm tra bước 1. Trả về (giá trị đã chuẩn hóa, lỗi)."""
    errors = {}
    try:
        day = dt.date.fromisoformat(data.get("date", ""))
    except ValueError:
        day = None
        errors["date"] = "Chọn ngày bạn muốn đến tiệm."
    time_str = data.get("time", "")
    if time_str not in content.BOOKING_SLOTS:
        errors["time"] = "Chọn một khung giờ."
    service = data.get("service", "")
    if service not in SERVICE_NAMES:
        errors["service"] = "Chọn dịch vụ."
    try:
        people = int(data.get("people", 1))
    except (TypeError, ValueError):
        people = 0
    if not 1 <= people <= content.BOOKING_MAX_PEOPLE:
        errors["people"] = f"Số người từ 1 đến {content.BOOKING_MAX_PEOPLE}."
    if day and "date" not in errors:
        today = timezone.localdate()
        if day < today:
            errors["date"] = "Ngày này đã qua. Chọn một ngày từ hôm nay trở đi."
        elif day > today + dt.timedelta(days=content.BOOKING_DAYS_AHEAD):
            errors["date"] = f"Chỉ nhận đặt lịch trong {content.BOOKING_DAYS_AHEAD} ngày tới."
    return {"date": day, "time": time_str, "service": service, "people": people}, errors


def check(data):
    values, errors = validate_request(data)
    if errors:
        return {"ok": False, "errors": errors}
    day, time_str = values["date"], values["time"]
    if is_free(day, time_str):
        return {"ok": True, "available": True, "date": day.isoformat(), "time": time_str, "label": label(day, time_str)}
    reason = "Khung giờ này đã qua." if is_past(day, time_str) else "Khung giờ này đã có khách đặt."
    return {"ok": True, "available": False, "reason": reason, "suggestions": nearest_free(day, time_str)}


def validate_contact(data, errors):
    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()
    if not name:
        errors["name"] = "Nhập họ tên."
    digits = [c for c in phone if c.isdigit()]
    if len(digits) < 9:
        errors["phone"] = "Nhập số điện thoại để tiệm liên hệ xác nhận."
    if email and "@" not in email:
        errors["email"] = "Email chưa đúng định dạng."
    return {"name": name, "phone": phone, "email": email, "note": data.get("note", "").strip()}


def book(values, contact, **extra):
    """
    Lưu lịch hẹn nếu khung giờ còn trống. Trả về Booking, hoặc None nếu khung
    vừa có người đặt (kể cả khi hai người bấm cùng lúc — ràng buộc DB chặn lại).
    extra: customer, service_request, source, status, staff_notes (dùng ở Admin).
    """
    day, time_str = values["date"], values["time"]
    if not is_free(day, time_str):
        return None
    try:
        return Booking.objects.create(
            date=day, time=time_str, service=values["service"], people=values["people"],
            name=contact["name"][:120], phone=contact["phone"][:32],
            email=contact["email"][:254], note=contact["note"][:1000], **extra,
        )
    except IntegrityError:
        return None


def create(data, account=None):
    values, errors = validate_request(data)
    contact = validate_contact(data, errors)
    if errors:
        return {"ok": False, "errors": errors}
    day, time_str = values["date"], values["time"]
    booking = book(values, contact, account=account)
    if booking is None:
        return {"ok": True, "booked": False, "reason": "Khung giờ này vừa có người đặt.",
                "suggestions": nearest_free(day, time_str)}
    name = contact["name"]
    return {
        "ok": True, "booked": True, "id": booking.pk, "label": label(day, time_str),
        "service": SERVICE_NAMES[values["service"]], "people": values["people"], "name": name,
    }
