"""
Admin Panel — Hỗ trợ khách hàng.

/management/support/        danh sách yêu cầu (form, chatbot, nhân viên ghi nhận)
/management/support/<pk>/   chi tiết: đoạn chat, phân công, trạng thái, ghi chú / lần liên hệ, ghép hồ sơ khách
"""

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from backoffice.models import Customer
from shop.forms import normalize_phone
from support.models import SupportNote, SupportTicket

from .permissions import can, role_required
from config.crypto import phone_match

CHANNELS = ["Điện thoại", "Zalo", "Email", "Tại cửa hàng"]


def _name(user):
    return user.get_full_name() or user.get_username()


def _note(ticket, text, user, kind="system", channel=""):
    SupportNote.objects.create(ticket=ticket, kind=kind, channel=channel, text=text,
                               created_by=user, created_by_name=_name(user))


def _staff_users():
    return [u for u in get_user_model().objects.filter(is_staff=True, is_active=True).order_by("username") if can(u, "store")]


@role_required("store")
def ticket_list(request):
    keyword = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    topic = request.GET.get("topic", "").strip()
    mine = request.GET.get("mine") == "1"
    source = request.GET.get("source", "").strip()
    tickets = SupportTicket.objects.select_related("assigned_to")
    if source in dict(SupportTicket.SOURCE_CHOICES):
        tickets = tickets.filter(source=source)
    else:
        source = ""
    if status == "open":
        tickets = tickets.filter(status__in=SupportTicket.OPEN_STATUSES)
    elif status in dict(SupportTicket.STATUS_CHOICES):
        tickets = tickets.filter(status=status)
    else:
        status = ""
    if topic in dict(SupportTicket.TOPIC_CHOICES):
        tickets = tickets.filter(topic=topic)
    else:
        topic = ""
    if mine:
        tickets = tickets.filter(assigned_to=request.user)
    if keyword:
        cond = (Q(full_name__icontains=keyword) | phone_match(keyword) | Q(message__icontains=keyword)
                | Q(reference__icontains=keyword))
        up = keyword.upper()
        if up.startswith("HT") and up[2:].isdigit():
            cond |= Q(pk=int(up[2:]))
        tickets = tickets.filter(cond)
    page_obj = Paginator(tickets, 25).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "backoffice/support_list.html", {
        "tickets": page_obj.object_list, "page_obj": page_obj, "keyword": keyword,
        "selected_status": status, "selected_topic": topic, "mine": mine, "selected_source": source,
        "status_choices": SupportTicket.STATUS_CHOICES, "topic_choices": SupportTicket.TOPIC_CHOICES,
        "new_count": SupportTicket.objects.filter(status="new").count(),
        "open_count": SupportTicket.objects.filter(status__in=SupportTicket.OPEN_STATUSES).count(),
        "chatbot_count": SupportTicket.objects.filter(source="chatbot", status__in=SupportTicket.OPEN_STATUSES).count(),
        "filter_query": params.urlencode(),
    })


@role_required("store")
def ticket_detail(request, pk):
    ticket = get_object_or_404(SupportTicket.objects.select_related("assigned_to", "customer"), pk=pk)
    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "status":
            new = request.POST.get("status", "")
            if new not in dict(SupportTicket.STATUS_CHOICES) or new == ticket.status:
                messages.error(request, "Trạng thái không hợp lệ.")
            elif new in ("resolved", "closed") and not ticket.notes.filter(kind="contact").exists():
                messages.error(request, "Ghi lại ít nhất một lần liên hệ khách trước khi đánh dấu đã giải quyết / đóng.")
            else:
                old = ticket.get_status_display()
                ticket.status = new
                ticket.resolved_at = timezone.now() if new in ("resolved", "closed") else None
                ticket.save(update_fields=["status", "resolved_at", "updated_at"])
                _note(ticket, f"Trạng thái: {old} → {ticket.get_status_display()}", request.user)
                messages.success(request, "Đã cập nhật trạng thái.")
        elif action == "assign":
            uid = request.POST.get("assigned_to", "")
            user = next((u for u in _staff_users() if str(u.pk) == uid), None) if uid else None
            if uid and user is None:
                messages.error(request, "Nhân viên không hợp lệ.")
            else:
                ticket.assigned_to = user
                if user and ticket.status == "new":
                    ticket.status = "in_progress"
                ticket.save(update_fields=["assigned_to", "status", "updated_at"])
                _note(ticket, f"Phân công: {_name(user) if user else 'bỏ phân công'}", request.user)
                messages.success(request, "Đã cập nhật phân công.")
        elif action == "note":
            text = request.POST.get("text", "").strip()[:3000]
            kind = request.POST.get("kind", "")
            channel = request.POST.get("channel", "")
            if not text:
                messages.error(request, "Vui lòng nhập nội dung.")
            elif kind not in ("contact", "internal") or (kind == "contact" and channel not in CHANNELS):
                messages.error(request, "Chọn loại ghi chú và kênh liên hệ hợp lệ.")
            else:
                _note(ticket, text, request.user, kind, channel if kind == "contact" else "")
                if kind == "contact" and ticket.status == "new":
                    ticket.status = "in_progress"
                    ticket.save(update_fields=["status", "updated_at"])
                messages.success(request, "Đã lưu.")
        elif action == "link_customer":
            cid = request.POST.get("customer_id", "")
            customer = Customer.objects.filter(pk=int(cid)).first() if cid.isdigit() else None
            if customer is None:
                messages.error(request, "Không tìm thấy hồ sơ khách.")
            else:
                ticket.customer = customer
                ticket.save(update_fields=["customer", "updated_at"])
                _note(ticket, f"Ghép với hồ sơ {customer.customer_code}", request.user)
                messages.success(request, "Đã ghép hồ sơ khách.")
        else:
            messages.error(request, "Thao tác không hợp lệ.")
        return redirect("backoffice:support_detail", pk=pk)

    digits = normalize_phone(ticket.phone)[-9:]
    # So khớp 9 số cuối sau khi bỏ dấu cách / +84 (gợi ý, nhân viên tự ghép).
    matches = []
    if len(digits) >= 9:
        ids = [pk for pk, phone in Customer.objects.values_list("pk", "phone")
               if normalize_phone(phone)[-9:] == digits][:10]
        matches = list(Customer.objects.filter(pk__in=ids))
    return render(request, "backoffice/support_detail.html", {
        "ticket": ticket, "status_choices": SupportTicket.STATUS_CHOICES, "staff_users": _staff_users(),
        "channels": CHANNELS, "matches": matches,
    })
