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


def _choice_counts(qs, field, choices):
    counts = dict(qs.values_list(field).annotate(n=Count("pk")))
    return [{"label": label, "count": counts.get(value, 0)} for value, label in choices]


@role_required("reports")
def reports(request):
    (start, end), error = _period(request)
    if error:
        messages.error(request, error)
    in_range = {"created_at__date__range": (start, end)}

    delivered = TailoringOrder.objects.filter(status="delivered", actual_delivery_date__range=(start, end)).prefetch_related("items")
    online = OnlineOrder.objects.filter(**in_range)
    online_done = online.filter(status=OnlineOrder.STATUS_COMPLETED, payment_status=OnlineOrder.PAYMENT_PAID)
    after_done = AlterationTicket.objects.filter(status="delivered", delivered_at__date__range=(start, end))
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
            "resolved": SupportTicket.objects.filter(resolved_at__date__range=(start, end)).count(),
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
