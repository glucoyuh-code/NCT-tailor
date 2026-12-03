"""
Admin Panel — Chỉnh sửa & hậu mãi.

/management/aftercare/                 danh sách phiếu
/management/aftercare/add/             tạo phiếu (?customer= / ?order= / ?request=)
/management/aftercare/<pk>/            chi tiết: trạng thái, xác nhận phí
/management/aftercare/<pk>/edit/       sửa thông tin phiếu (khi chưa đóng)
"""

from decimal import Decimal

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from aftercare.models import AlterationTicket
from aftercare.services import change_status, confirm_fee
from backoffice.models import ServiceRequest
from orders.models import TailoringOrder

from .aftercare_forms import AlterationTicketForm
from .permissions import role_required
from config.crypto import phone_match


@role_required("store")
def ticket_list(request):
    keyword = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    fee = request.GET.get("fee", "").strip()
    tickets = AlterationTicket.objects.select_related("customer", "tailoring_order")
    if status == "open":
        tickets = tickets.exclude(status__in=[AlterationTicket.STATUS_DELIVERED, AlterationTicket.STATUS_CANCELLED])
    elif status in dict(AlterationTicket.STATUS_CHOICES):
        tickets = tickets.filter(status=status)
    else:
        status = ""
    if fee in dict(AlterationTicket.FEE_CHOICES):
        tickets = tickets.filter(fee_type=fee)
    else:
        fee = ""
    if keyword:
        cond = Q(customer__full_name__icontains=keyword) | phone_match(keyword, "customer__phone_index") | Q(garment__icontains=keyword)
        up = keyword.upper()
        if up[2:].isdigit():
            if up.startswith("CS"):
                cond |= Q(pk=int(up[2:]))
            elif up.startswith("DH"):
                cond |= Q(tailoring_order_id=int(up[2:]))
        tickets = tickets.filter(cond)
    page_obj = Paginator(tickets, 25).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    open_qs = AlterationTicket.objects.exclude(status__in=[AlterationTicket.STATUS_DELIVERED, AlterationTicket.STATUS_CANCELLED])
    return render(request, "backoffice/aftercare_list.html", {
        "tickets": page_obj.object_list, "page_obj": page_obj, "keyword": keyword,
        "selected_status": status, "selected_fee": fee,
        "status_choices": AlterationTicket.STATUS_CHOICES, "fee_choices": AlterationTicket.FEE_CHOICES,
        "open_count": open_qs.count(),
        "fee_pending_count": open_qs.filter(fee_type=AlterationTicket.FEE_PENDING).count(),
        "ready_count": AlterationTicket.objects.filter(status=AlterationTicket.STATUS_READY).count(),
        "filter_query": params.urlencode(),
    })


def _initial_from_query(request):
    initial = {}
    order_id = request.GET.get("order", "")
    request_id = request.GET.get("request", "")
    customer_id = request.GET.get("customer", "")
    if order_id.isdigit():
        order = TailoringOrder.objects.filter(pk=int(order_id)).first()
        if order:
            initial.update(customer=order.customer_id, tailoring_order=order.pk)
    if request_id.isdigit():
        sr = ServiceRequest.objects.filter(pk=int(request_id)).first()
        if sr:
            initial.update(customer=sr.customer_id, service_request=sr.pk)
            details = {d.get("key"): d.get("value") for d in sr.service_details or []}
            if details.get("alteration_items"):
                initial["garment"] = details["alteration_items"]
            work = ", ".join(v for v in [details.get("alteration_works"), sr.description] if v)
            if work:
                initial["work"] = work
            if str(details.get("item_count", "")).isdigit():
                initial["item_count"] = int(details["item_count"])
    if not initial and customer_id.isdigit():
        initial["customer"] = int(customer_id)
    return initial


@role_required("store")
def ticket_create(request):
    form = AlterationTicketForm(request.POST or None, initial=_initial_from_query(request))
    if request.method == "POST" and form.is_valid():
        ticket = form.save(commit=False)
        ticket.created_by_name = request.user.get_full_name() or request.user.get_username()
        ticket.save()
        messages.success(request, f"Đã tạo phiếu {ticket.code}. Nhớ xác nhận phí (miễn phí / có phí).")
        return redirect("backoffice:aftercare_detail", pk=ticket.pk)
    return render(request, "backoffice/aftercare_form.html", {"form": form, "ticket": None})


@role_required("store")
def ticket_edit(request, pk):
    ticket = get_object_or_404(AlterationTicket, pk=pk)
    if not ticket.is_open:
        messages.error(request, "Phiếu đã đóng, không sửa được.")
        return redirect("backoffice:aftercare_detail", pk=pk)
    form = AlterationTicketForm(request.POST or None, instance=ticket)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Đã cập nhật {ticket.code}.")
        return redirect("backoffice:aftercare_detail", pk=pk)
    return render(request, "backoffice/aftercare_form.html", {"form": form, "ticket": ticket})


@role_required("store")
def ticket_detail(request, pk):
    ticket = get_object_or_404(
        AlterationTicket.objects.select_related("customer", "tailoring_order", "service_request"), pk=pk)
    if request.method == "POST":
        action = request.POST.get("action", "")
        try:
            if action == "status":
                change_status(ticket, request.POST.get("status", ""), request.user)
                messages.success(request, "Đã cập nhật trạng thái phiếu.")
            elif action == "fee":
                raw = request.POST.get("fee_amount", "").replace(".", "").replace(",", "").replace(" ", "")
                amount = None
                if raw:
                    if not raw.isdigit() or len(raw) > 10:
                        raise ValidationError("Số tiền không hợp lệ (nhập số VNĐ, ví dụ 150000).")
                    amount = Decimal(raw)
                confirm_fee(ticket, request.POST.get("fee_type", ""), amount, request.POST.get("fee_note", ""), request.user)
                messages.success(request, "Đã xác nhận phí.")
            else:
                raise ValidationError("Thao tác không hợp lệ.")
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
        return redirect("backoffice:aftercare_detail", pk=pk)
    return render(request, "backoffice/aftercare_detail.html", {"ticket": ticket, "next_statuses": ticket.next_statuses()})
