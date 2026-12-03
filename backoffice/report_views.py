"""
Admin Panel — Báo cáo & Cài đặt (chỉ Quản lý).

/management/reports/   số liệu theo khoảng ngày, tính trực tiếp từ dữ liệu thật
/management/settings/  thông tin cửa hàng hiển thị trên website
"""

import datetime as dt
from decimal import Decimal

from django import forms
from django.contrib import messages
from django.db.models import Count, Sum
from django.shortcuts import redirect, render
from django.utils import timezone

from aftercare.models import AlterationTicket
from backoffice.models import ServiceRequest
from inventory.models import LOW_STOCK_THRESHOLD, Fabric, StockMovement
from orders.models import TailoringOrder
from pages.models import Booking, SiteSettings
from shop.models import OnlineOrder
from support.models import SupportTicket

from .permissions import role_required

MAX_DAYS = 366
METERS = Decimal("0.01")


def _meters(value):
    """SQLite cộng DecimalField thành số dài (3.2000000001) — làm tròn về 2 chữ số."""
    return Decimal(str(value or 0)).quantize(METERS)


def _money(value):
    return Decimal(str(value or 0)).quantize(Decimal("1"))


def _period(request):
    today = timezone.localdate()
    default = (today.replace(day=1), today)
    raw_from, raw_to = request.GET.get("from", ""), request.GET.get("to", "")
    if not raw_from and not raw_to:
        return default, ""
    try:
        start = dt.date.fromisoformat(raw_from)
        end = dt.date.fromisoformat(raw_to)
    except ValueError:
        return default, "Ngày không hợp lệ, đang hiển thị tháng này."
    if start > end:
        return default, "Ngày bắt đầu phải trước ngày kết thúc, đang hiển thị tháng này."
    if (end - start).days > MAX_DAYS:
        return default, "Khoảng thời gian tối đa 1 năm, đang hiển thị tháng này."
    return (start, end), ""


REVENUE_SOURCES = (
    ("tailoring", "Đơn may đã bàn giao"),
    ("online", "Đơn online đã thanh toán"),
    ("aftercare", "Phí chỉnh sửa đã thu"),
)


def revenue_daily(start, end):
    """
    Doanh thu theo từng ngày trong [start, end], cùng quy tắc với trang Báo cáo:
    - Đơn may: giá trị đơn đã bàn giao, theo ngày bàn giao thực tế.
    - Đơn online: đơn Hoàn tất + Đã thanh toán, theo ngày đặt.
    - Chỉnh sửa: phí của phiếu có phí đã trả khách, theo ngày trả.
    Trả về danh sách {date, tailoring, online, aftercare, total}, đủ mọi ngày (ngày trống = 0).
    """
    days = {start + dt.timedelta(n): {k: Decimal("0") for k, _ in REVENUE_SOURCES} for n in range((end - start).days + 1)}
    for o in TailoringOrder.objects.filter(status="delivered", actual_delivery_date__range=(start, end)).prefetch_related("items"):
        days[o.actual_delivery_date]["tailoring"] += o.total_amount
    for o in OnlineOrder.objects.filter(status=OnlineOrder.STATUS_COMPLETED, payment_status=OnlineOrder.PAYMENT_PAID,
                                        **day_range("created_at", start, end)):
        day = timezone.localtime(o.created_at).date()
        if day in days:
            days[day]["online"] += o.total
    for t in AlterationTicket.objects.filter(status="delivered", fee_type="paid", **day_range("delivered_at", start, end)):
        day = timezone.localtime(t.delivered_at).date()
        if day in days:
            days[day]["aftercare"] += t.fee_amount
    rows = []
    for day in sorted(days):
        row = {k: _money(v) for k, v in days[day].items()}
        row["date"] = day
        row["total"] = sum(row[k] for k, _ in REVENUE_SOURCES)
        rows.append(row)
    return rows


def _sum_rows(rows):
    out = {k: sum((r[k] for r in rows), Decimal("0")) for k, _ in REVENUE_SOURCES}
    out["total"] = sum(out.values(), Decimal("0"))
    return out


def _change(now, before):
    """% thay đổi so với kỳ trước; None khi kỳ trước bằng 0 (không so sánh được)."""
    if not before:
        return None
    return round((now - before) * 100 / before)


def revenue_overview(today=None, chart_days=30):
    """Số liệu doanh thu cho Dashboard của Quản lý: hôm nay, 7 ngày, tháng này (so cùng kỳ tháng trước), biểu đồ 30 ngày."""
    today = today or timezone.localdate()
    month_start = today.replace(day=1)
    prev_end = month_start - dt.timedelta(days=1)
    prev_start = prev_end.replace(day=1)
    prev_same = prev_start + dt.timedelta(days=min(today.day, prev_end.day) - 1)   # cùng kỳ tháng trước

    first = min(today - dt.timedelta(days=chart_days - 1), prev_start)
    rows = revenue_daily(first, today)
    by_day = {r["date"]: r for r in rows}

    def between(a, b):
        return _sum_rows([by_day[d] for d in by_day if a <= d <= b])

    month = between(month_start, today)
    prev = between(prev_start, prev_same)
    chart = [by_day[today - dt.timedelta(days=n)] for n in range(chart_days - 1, -1, -1)]
    peak = max((r["total"] for r in chart), default=Decimal("0"))

    # cột chồng cho biểu đồ (tính % chiều cao ở đây để template chỉ việc vẽ)
    bars = []
    for r in chart:
        segs, offset = [], Decimal("0")
        for key, label in REVENUE_SOURCES:
            pct = (r[key] * 100 / peak) if peak else Decimal("0")
            if r[key]:
                segs.append({"key": key, "label": label, "value": r[key], "y": float(100 - offset - pct), "h": float(pct)})
            offset += pct
        bars.append({"date": r["date"], "total": r["total"], "segs": segs, "is_today": r["date"] == today})

    return {
        "today": by_day[today]["total"],
        "week": between(today - dt.timedelta(days=6), today)["total"],
        "month": month,
        "prev_month": prev["total"],
        "prev_label": f"{prev_start:%d/%m}–{prev_same:%d/%m}",
        "change": _change(month["total"], prev["total"]),
        "sources": [{"key": k, "label": label, "value": month[k]} for k, label in REVENUE_SOURCES],
        "bars": bars,
        "peak": peak,
        "chart_total": _sum_rows(chart)["total"],
        "chart_days": chart_days,
    }


def day_range(field, start, end):
    """
    Lọc DateTimeField theo ngày [start, end] (giờ Việt Nam) bằng khoảng thời gian thay vì `__date`:
    MySQL cần bảng múi giờ cho `__date` (Windows thường không có) → dùng khoảng chạy đúng trên mọi CSDL.
    """
    tz = timezone.get_current_timezone()
    lo = timezone.make_aware(dt.datetime.combine(start, dt.time.min), tz)
    hi = timezone.make_aware(dt.datetime.combine(end + dt.timedelta(days=1), dt.time.min), tz)
    return {f"{field}__gte": lo, f"{field}__lt": hi}


def _choice_counts(qs, field, choices):
    counts = dict(qs.values_list(field).annotate(n=Count("pk")))
    return [{"label": label, "count": counts.get(value, 0)} for value, label in choices]


@role_required("reports")
def reports(request):
    (start, end), error = _period(request)
    if error:
        messages.error(request, error)
    in_range = day_range("created_at", start, end)

    delivered = TailoringOrder.objects.filter(status="delivered", actual_delivery_date__range=(start, end)).prefetch_related("items")
    online = OnlineOrder.objects.filter(**in_range)
    online_done = online.filter(status=OnlineOrder.STATUS_COMPLETED, payment_status=OnlineOrder.PAYMENT_PAID)
    after_done = AlterationTicket.objects.filter(status="delivered", **day_range("delivered_at", start, end))
    movements = StockMovement.objects.filter(**in_range)
    fabric_out = (movements.filter(movement_type="out").values("fabric__code", "fabric__name")
                  .annotate(meters=Sum("change")).order_by("meters")[:10])

    context = {
        "start": start, "end": end,
        "tailoring": {
            "created": TailoringOrder.objects.filter(**in_range).count(),
            "delivered": delivered.count(),
            "delivered_value": sum((o.total_amount for o in delivered), Decimal("0")),
            "active_now": TailoringOrder.objects.filter(status="active").count(),
        },
        "online": {
            "created": online.count(),
            "by_status": _choice_counts(online, "status", OnlineOrder.STATUS_CHOICES),
            "revenue": sum((o.total for o in online_done), Decimal("0")),
            "completed": online_done.count(),
        },
        "aftercare": {
            "created": AlterationTicket.objects.filter(**in_range).count(),
            "delivered": after_done.count(),
            "free": after_done.filter(fee_type="free").count(),
            "fees": _money(after_done.filter(fee_type="paid").aggregate(s=Sum("fee_amount"))["s"]),
        },
        "requests": _choice_counts(ServiceRequest.objects.filter(**in_range), "service_type",
                                   ServiceRequest.ACTIVE_SERVICE_CHOICES),
        "bookings": _choice_counts(Booking.objects.filter(date__range=(start, end)), "status", Booking.STATUS_CHOICES),
        "fabric": {
            "in": _meters(movements.filter(movement_type="in").aggregate(s=Sum("change"))["s"]),
            "out": -_meters(movements.filter(movement_type="out").aggregate(s=Sum("change"))["s"]) + 0,
            "adjust": movements.filter(movement_type="adjust").count(),
            "top_out": [{"code": r["fabric__code"], "name": r["fabric__name"], "meters": -_meters(r["meters"])} for r in fabric_out],
            "low": Fabric.objects.active().low_stock().count(),
            "out_of_stock": Fabric.objects.active().out_of_stock().count(),
        },
        "support": {
            "created": SupportTicket.objects.filter(**in_range).count(),
            "from_chatbot": SupportTicket.objects.filter(source="chatbot", **in_range).count(),
            "resolved": SupportTicket.objects.filter(**day_range("resolved_at", start, end)).count(),
            "open_now": SupportTicket.objects.filter(status__in=SupportTicket.OPEN_STATUSES).count(),
        },
        "threshold": LOW_STOCK_THRESHOLD,
    }
    return render(request, "backoffice/reports.html", context)


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = ["store_name", "street", "city", "visit_note", "opening_hours", "phone", "email",
                  "instagram_url", "facebook_url", "tiktok_url", "youtube_url"]

    def clean_phone(self):
        phone = (self.cleaned_data.get("phone") or "").strip()
        if phone:
            from shop.forms import clean_phone_value
            phone = clean_phone_value(phone)
        return phone

    def _clean_url(self, name, host):
        url = (self.cleaned_data.get(name) or "").strip()
        if url and host not in url.lower():
            raise forms.ValidationError(f"Đường dẫn phải là trang {host}.")
        return url

    def clean_instagram_url(self):
        return self._clean_url("instagram_url", "instagram.com")

    def clean_facebook_url(self):
        return self._clean_url("facebook_url", "facebook.com")

    def clean_tiktok_url(self):
        return self._clean_url("tiktok_url", "tiktok.com")

    def clean_youtube_url(self):
        url = (self.cleaned_data.get("youtube_url") or "").strip()
        if url and not any(h in url.lower() for h in ("youtube.com", "youtu.be")):
            raise forms.ValidationError("Đường dẫn phải là trang youtube.com.")
        return url


@role_required("settings")
def site_settings(request):
    instance = SiteSettings.load()
    form = SiteSettingsForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.updated_by_name = request.user.get_full_name() or request.user.get_username()
        obj.save()
        messages.success(request, "Đã lưu cài đặt. Website hiển thị thông tin mới ngay.")
        return redirect("backoffice:site_settings")
    return render(request, "backoffice/settings.html", {
        "form": form, "settings_obj": instance, "threshold": LOW_STOCK_THRESHOLD,
    })
