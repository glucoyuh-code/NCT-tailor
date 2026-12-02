"""Trang hỗ trợ khách hàng (/support/) và API chatbot."""

import json

from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.utils import current_account

from . import ai_chat
from .chatbot import MAX_MESSAGE, MAX_TURNS, SESSION_KEY, reply_to
from .forms import HandoffForm, SupportForm
from .models import SupportTicket


def _create_ticket(data, source, transcript=None, account=None):
    return SupportTicket.objects.create(
        full_name=data["full_name"], phone=data["phone"], email=data.get("email") or "",
        topic=data.get("topic") or "other", reference=data.get("reference") or "",
        message=data.get("message") or "(Khách yêu cầu nhân viên liên hệ qua chatbot)",
        transcript=transcript or [], source=source, account=account,
        customer=account.customers.order_by("-created_at").first() if account else None,
    )


def support_page(request):
    account = current_account(request)
    initial = {"full_name": account.user.first_name, "phone": account.phone, "email": account.user.email} if account else {}
    form = SupportForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        ticket = _create_ticket(form.cleaned_data, "form", account=account)
        request.session["support_receipt"] = ticket.code
        return redirect("support")
    receipt = request.session.pop("support_receipt", None)
    return render(request, "support.html", {"form": form, "receipt": receipt})


def _chat_state(request):
    state = request.session.get(SESSION_KEY)
    if not isinstance(state, dict):
        state = {"log": [], "turns": 0}
    return state


@require_POST
def chat_api(request):
    try:
        payload = json.loads(request.body or b"{}")
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "Dữ liệu không hợp lệ."}, status=400)
    message = str(payload.get("message", "")).strip()[:MAX_MESSAGE]
    state = _chat_state(request)
    if state.get("turns", 0) >= MAX_TURNS:
        return JsonResponse({"reply": "Cuộc trò chuyện đã khá dài. Bạn để lại thông tin để nhân viên hỗ trợ trực tiếp nhé.",
                             "links": [], "suggestions": [], "handoff": True})
    answer = reply_to(message, state)
    if answer.pop("fallback", False) and message and ai_chat.enabled() and ai_chat.check_rate_limit(request):
        answer = ai_chat.ask(message, state.get("log", [])) or answer
    now = timezone.localtime().strftime("%H:%M")
    state["log"] = (state.get("log", []) + [{"from": "khach", "text": message, "at": now},
                                            {"from": "bot", "text": answer["reply"], "at": now}])[-40:]
    state["turns"] = state.get("turns", 0) + 1
    request.session[SESSION_KEY] = state
    return JsonResponse(answer)


@require_POST
def chat_handoff(request):
    form = HandoffForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"ok": False, "errors": {k: v[0] for k, v in form.errors.items()}}, status=400)
    state = _chat_state(request)
    ticket = _create_ticket(form.cleaned_data, "chatbot", state.get("log", []), current_account(request))
    request.session[SESSION_KEY] = {"log": [], "turns": 0}
    return JsonResponse({"ok": True, "code": ticket.code,
                         "reply": f"Đã chuyển tới nhân viên (mã {ticket.code}). NCT Tailor sẽ liên hệ số {ticket.phone} sớm nhất."})
