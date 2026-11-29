"""
Đặt lịch: kiểm tra khung giờ trống, đề xuất khung gần nhất, tạo lịch hẹn.

Quy tắc: mỗi (ngày, khung giờ) nhận một lượt đặt. Khung giờ và dịch vụ cấu hình
trong pages/content.py (BOOKING_SLOTS, BOOKING_SERVICES).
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


def is_free(day, time_str):
    return not is_past(day, time_str) and not Booking.objects.filter(date=day, time=time_str).exists()


def nearest_free(day, time_str, limit=4, days=7):
    """Các khung trống gần thời điểm khách muốn nhất (trong ±`days` ngày, không lấy giờ đã qua)."""
    wanted = _slot_datetime(day, time_str)
    first = max(day - dt.timedelta(days=days), timezone.localdate())
    last = day + dt.timedelta(days=days)
    taken = set(
        Booking.objects.filter(date__gte=first, date__lte=last).values_list("date", "time")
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


def create(data):
    values, errors = validate_request(data)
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
    if errors:
        return {"ok": False, "errors": errors}
    day, time_str = values["date"], values["time"]
    if not is_free(day, time_str):
        return {"ok": True, "booked": False, "reason": "Khung giờ này vừa có người đặt.",
                "suggestions": nearest_free(day, time_str)}
    try:
        booking = Booking.objects.create(
            date=day, time=time_str, service=values["service"], people=values["people"],
            name=name[:120], phone=phone[:32], email=email[:254], note=data.get("note", "").strip()[:1000],
        )
    except IntegrityError:  # hai người đặt cùng lúc
        return {"ok": True, "booked": False, "reason": "Khung giờ này vừa có người đặt.",
                "suggestions": nearest_free(day, time_str)}
    return {
        "ok": True, "booked": True, "id": booking.pk, "label": label(day, time_str),
        "service": SERVICE_NAMES[values["service"]], "people": values["people"], "name": name,
    }
