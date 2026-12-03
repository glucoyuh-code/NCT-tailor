"""Trang hỗ trợ khách hàng (/support/) và API chatbot."""

import json

from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.utils import current_account

from . import ai_chat
from .chatbot import MAX_MESSAGE, MAX_TURNS, PRODUCT_SUGGESTIONS, SESSION_KEY, SUGGESTIONS, reply_to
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


def _viewed_product(request, slug, state, now):
    """
    Sản phẩm khách đang xem (chatbot mở từ trang chi tiết). Lần đầu gặp sản phẩm này
    thì ghi vào đoạn chat kèm link, để nhân viên nhận yêu cầu biết khách hỏi về món nào.
    """
    from catalog.models import Product

    slug = str(slug or "")[:200]
    product = Product.objects.published().select_related("category").filter(slug=slug).first() if slug else None
    if product is not None and state.get("product") != product.slug:
        state["product"] = product.slug
        url = request.build_absolute_uri(product.get_absolute_url())
        state["log"] = state.get("log", []) + [{"from": "he_thong", "text": f"Khách đang xem: {product.name} — {url}", "at": now}]
    return product


def _viewed_order(code, state, now):
    """
    Mã đơn khách đang xem (chatbot mở từ trang tra cứu / chi tiết đơn). Chỉ ghi mã vào đoạn chat
    để nhân viên biết khách hỏi đơn nào; không trả thông tin đơn qua chat.
    """
    code = str(code or "").strip().upper()[:20]
    if not (code[:2] in ("OD", "DH") and code[2:].isdigit()):
        return ""
    if state.get("order") != code:
        state["order"] = code
        kind = "đơn may" if code.startswith("DH") else "đơn mua online"
        state["log"] = state.get("log", []) + [{"from": "he_thong", "text": f"Khách đang hỏi về {kind} {code}", "at": now}]
    return code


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
    now = timezone.localtime().strftime("%H:%M")
    product = _viewed_product(request, payload.get("product"), state, now)
    _viewed_order(payload.get("order"), state, now)
    answer = reply_to(message, state, product)
    if answer.pop("fallback", False) and message and ai_chat.enabled() and ai_chat.check_rate_limit(request):
        answer = ai_chat.ask(message, state.get("log", []), product) or answer
    if product is not None and answer.get("suggestions") == SUGGESTIONS:
        answer["suggestions"] = PRODUCT_SUGGESTIONS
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
    data = dict(form.cleaned_data)
    order_code = state.get("order", "")
    if order_code and not data.get("reference"):
        # Gắn ngữ cảnh: mã đơn khách đang xem đi thẳng vào yêu cầu hỗ trợ.
        data["reference"] = order_code
        if not data.get("topic") or data.get("topic") == "other":
            data["topic"] = "tailoring" if order_code.startswith("DH") else "online_order"
    ticket = _create_ticket(data, "chatbot", state.get("log", []), current_account(request))
    request.session[SESSION_KEY] = {"log": [], "turns": 0}
    return JsonResponse({"ok": True, "code": ticket.code,
                         "reply": f"Đã chuyển tới nhân viên (mã {ticket.code}). NCT Tailor sẽ liên hệ số {ticket.phone} sớm nhất."})
