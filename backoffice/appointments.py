"""
Quản lý lịch hẹn tư vấn tại cửa hàng (Admin).

- Lịch khách tự đặt ở /appointment/ và lịch nhân viên tạo dùng chung model
  pages.Booking và chung logic khung giờ trong pages/booking.py.
- Lịch có thể gắn với một yêu cầu dịch vụ online và một hồ sơ khách hàng.
- Không tự gộp khách theo số điện thoại: hệ thống chỉ gợi ý, nhân viên bấm chọn.
- Không tạo đơn may hay đặt cọc ở bước này.
"""

import datetime as dt

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET

from pages import booking as booking_logic
from pages import content
from pages.models import Booking

from .appointment_forms import (
    SERVICE_TO_BOOKING,
    AppointmentCreateForm,
    AppointmentRescheduleForm,
    AppointmentUpdateForm,
)
from .customer_matching import same_phone_customers
from .models import Customer, ServiceRequest

STAFF = staff_member_required(login_url="/admin/login/")

SCOPES = [
    ("upcoming", "Sắp tới"),
    ("today", "Hôm nay"),
    ("past", "Đã qua"),
    ("cancelled", "Đã hủy"),
    ("all", "Tất cả"),
]


def _int_param(request, name):
    value = request.GET.get(name) or request.POST.get(name) or ""
    return int(value) if value.isdigit() else None


# ------------------------------------------------------------------ danh sách

@STAFF
def appointment_list(request):
    today = timezone.localdate()
    scope = request.GET.get("scope", "upcoming")
    if scope not in dict(SCOPES):
        scope = "upcoming"
    status = request.GET.get("status", "")
    keyword = request.GET.get("q", "").strip()

    items = Booking.objects.select_related("customer", "service_request")
    if scope == "upcoming":
        items = items.filter(date__gte=today).exclude(status="cancelled")
    elif scope == "today":
        items = items.filter(date=today)
    elif scope == "past":
        items = items.filter(date__lt=today).exclude(status="cancelled").order_by("-date", "-time")
    elif scope == "cancelled":
        items = items.filter(status="cancelled").order_by("-date", "-time")
    else:
        items = items.order_by("-date", "-time")

    if status in dict(Booking.STATUS_CHOICES):
        items = items.filter(status=status)
    else:
        status = ""

    if keyword:
        filters = Q(name__icontains=keyword) | Q(phone__icontains=keyword) | Q(email__icontains=keyword)
        upper = keyword.upper()
        if upper.startswith("LH") and upper[2:].isdigit():
            filters |= Q(pk=int(upper[2:]))
        if upper.startswith("YC") and upper[2:].isdigit():
            filters |= Q(service_request_id=int(upper[2:]))
        items = items.filter(filters)

    active = Booking.objects.exclude(status="cancelled")
    return render(request, "backoffice/appointments.html", {
        "appointments": items,
        "scopes": SCOPES,
        "scope": scope,
        "status_choices": Booking.STATUS_CHOICES,
        "selected_status": status,
        "keyword": keyword,
        "today": today,
        "today_count": active.filter(date=today).count(),
        "upcoming_count": active.filter(date__gte=today).count(),
        "waiting_count": active.filter(date__gte=today, status="booked").count(),
    })


# ------------------------------------------------------------------ khung giờ (JSON)

@STAFF
@require_GET
def appointment_slots(request):
    """Tình trạng các khung giờ của một ngày — dùng cho ô chọn giờ trong form Admin."""
    try:
        day = dt.date.fromisoformat(request.GET.get("date", ""))
    except ValueError:
        return JsonResponse({"ok": False, "slots": []}, status=400)
    return JsonResponse({
        "ok": True,
        "slots": booking_logic.day_slots(day, exclude_pk=_int_param(request, "exclude")),
    })


# ------------------------------------------------------------------ tạo mới

def _prefill(service_request, customer):
    initial = {"status": "confirmed", "people": 1}
    source = customer or (service_request.customer if service_request else None)
    if source:
        initial.update(name=source.full_name, phone=source.phone, email=source.email)
    if service_request:
        initial["service"] = SERVICE_TO_BOOKING.get(service_request.service_type, "consult")
        details = {d.get("key"): d.get("value") for d in service_request.service_details or []}
        for key in ("headcount", "quantity"):
            if str(details.get(key, "")).isdigit():
                initial["people"] = min(int(details[key]), content.BOOKING_MAX_PEOPLE)
        day = service_request.preferred_date
        if day and day >= timezone.localdate():
            initial["date"] = day
        initial["note"] = f"Từ yêu cầu {service_request.request_code}."
    return initial


@STAFF
def appointment_create(request):
    service_request = None
    customer = None
    request_id = _int_param(request, "request")
    customer_id = _int_param(request, "customer")
    if request_id:
        service_request = get_object_or_404(ServiceRequest.objects.select_related("customer"), pk=request_id)
        customer = service_request.customer
    elif customer_id:
        customer = get_object_or_404(Customer, pk=customer_id)

    suggestions = []
    if request.method == "POST":
        form = AppointmentCreateForm(request.POST)
        if form.is_valid():
            data = form.booking_data()
            values, errors = booking_logic.validate_request(data)
            contact = booking_logic.validate_contact(data, errors)
            for field, message in errors.items():
                form.add_error(field if field in form.fields else None, message)
            if not errors:
                appointment = booking_logic.book(
                    values, contact,
                    customer=customer,
                    service_request=service_request,
                    source="staff",
                    status=form.cleaned_data["status"],
                    staff_notes=form.cleaned_data.get("staff_notes") or "",
                )
                if appointment:
                    messages.success(request, f"Đã tạo lịch hẹn {appointment.code} — {booking_logic.label(values['date'], values['time'])}.")
                    return redirect("backoffice:appointment_detail", pk=appointment.pk)
                form.add_error("time", "Khung giờ này đã có lịch. Chọn một khung gợi ý bên dưới.")
                suggestions = booking_logic.nearest_free(values["date"], values["time"])
    else:
        initial = _prefill(service_request, customer)
        for key in ("date", "time"):
            if request.GET.get(key):
                initial[key] = request.GET[key]
        form = AppointmentCreateForm(initial=initial)

    return render(request, "backoffice/appointment_form.html", {
        "form": form,
        "service_request": service_request,
        "customer": customer,
        "suggestions": suggestions,
        "slots_url": reverse("backoffice:appointment_slots"),
        "max_days": content.BOOKING_DAYS_AHEAD,
    })


# ------------------------------------------------------------------ chi tiết

@STAFF
def appointment_detail(request, pk):
    appointment = get_object_or_404(
        Booking.objects.select_related("customer", "service_request", "service_request__customer"), pk=pk,
    )
    update_form = AppointmentUpdateForm(instance=appointment)
    reschedule_form = AppointmentRescheduleForm(initial={"date": appointment.date, "time": appointment.time})

    if request.method == "POST":
        action = request.POST.get("action", "")

        if action == "update":
            was_cancelled = appointment.status == "cancelled"  # đọc trước khi form gán giá trị mới
            update_form = AppointmentUpdateForm(request.POST, instance=appointment)
            if update_form.is_valid():
                if (update_form.cleaned_data["status"] != "cancelled" and was_cancelled
                        and booking_logic.is_taken(appointment.date, appointment.time, exclude_pk=appointment.pk)):
                    update_form.add_error("status", "Khung giờ cũ đã có lịch khác — hãy đổi giờ trước khi mở lại lịch này.")
                else:
                    update_form.save()
                    messages.success(request, "Đã cập nhật lịch hẹn.")
                    return redirect("backoffice:appointment_detail", pk=pk)

        elif action == "reschedule":
            reschedule_form = AppointmentRescheduleForm(request.POST)
            if reschedule_form.is_valid():
                day = reschedule_form.cleaned_data["date"]
                slot = reschedule_form.cleaned_data["time"]
                if booking_logic.is_past(day, slot):
                    reschedule_form.add_error("time", "Khung giờ này đã qua.")
                elif booking_logic.is_taken(day, slot, exclude_pk=appointment.pk):
                    reschedule_form.add_error("time", "Khung giờ này đã có lịch khác.")
                else:
                    old = booking_logic.label(appointment.date, appointment.time)
                    appointment.date, appointment.time = day, slot
                    if appointment.status in ("cancelled", "no_show"):
                        appointment.status = "confirmed"
                    appointment.save()
                    messages.success(request, f"Đã đổi lịch từ {old} sang {booking_logic.label(day, slot)}.")
                    return redirect("backoffice:appointment_detail", pk=pk)

        elif action == "link_customer":
            target = get_object_or_404(Customer, pk=_int_param(request, "customer_id") or 0)
            appointment.customer = target
            appointment.save(update_fields=["customer", "updated_at"])
            messages.success(request, f"Đã liên kết với hồ sơ {target.customer_code}.")
            return redirect("backoffice:appointment_detail", pk=pk)

        elif action == "create_customer":
            customer = Customer.objects.create(
                full_name=appointment.name, phone=appointment.phone, email=appointment.email,
            )
            appointment.customer = customer
            appointment.save(update_fields=["customer", "updated_at"])
            messages.success(request, f"Đã tạo hồ sơ {customer.customer_code} từ lịch hẹn.")
            return redirect("backoffice:appointment_detail", pk=pk)

        elif action == "unlink_customer":
            appointment.customer = None
            appointment.save(update_fields=["customer", "updated_at"])
            messages.success(request, "Đã bỏ liên kết hồ sơ khách hàng.")
            return redirect("backoffice:appointment_detail", pk=pk)

        elif action == "link_request":
            target = get_object_or_404(ServiceRequest, pk=_int_param(request, "request_id") or 0)
            if appointment.customer_id and target.customer_id != appointment.customer_id:
                messages.error(request, "Yêu cầu này thuộc hồ sơ khách khác.")
            else:
                appointment.service_request = target
                appointment.customer = appointment.customer or target.customer
                appointment.save(update_fields=["service_request", "customer", "updated_at"])
                messages.success(request, f"Đã liên kết với yêu cầu {target.request_code}.")
            return redirect("backoffice:appointment_detail", pk=pk)

        elif action == "unlink_request":
            appointment.service_request = None
            appointment.save(update_fields=["service_request", "updated_at"])
            messages.success(request, "Đã bỏ liên kết yêu cầu dịch vụ.")
            return redirect("backoffice:appointment_detail", pk=pk)

    matches = [] if appointment.customer_id else same_phone_customers(appointment.phone)
    linkable_requests = []
    if appointment.customer_id and not appointment.service_request_id:
        linkable_requests = appointment.customer.service_requests.exclude(status="cancelled")

    return render(request, "backoffice/appointment_detail.html", {
        "appointment": appointment,
        "label": booking_logic.label(appointment.date, appointment.time),
        "update_form": update_form,
        "reschedule_form": reschedule_form,
        "matches": matches,
        "linkable_requests": linkable_requests,
        "slots_url": reverse("backoffice:appointment_slots"),
    })
