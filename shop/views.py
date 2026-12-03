"""Giỏ hàng, đặt hàng và tra cứu đơn (trang công khai)."""

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from accounts.utils import current_account
from catalog.models import Product

from . import cart as cart_store
from .forms import CheckoutForm, TrackOrderForm, normalize_phone
from .models import OnlineOrder
from .services import place_order


@never_cache
def cart(request):
    lines, removed = cart_store.lines(request)
    for name in removed:
        messages.warning(request, f"“{name}” hiện không còn bán online nên đã được bỏ khỏi giỏ.")
    return render(request, "cart.html", {"lines": lines, "subtotal": cart_store.subtotal(lines)})


def _wants_json(request):
    return request.headers.get("X-Requested-With") == "XMLHttpRequest"


@require_POST
def cart_add(request):
    """
    Thêm vào giỏ. Form thường → chuyển tới giỏ hàng; nút giỏ trên trang sản phẩm
    (fetch, X-Requested-With) → trả JSON {ok, count} để chạy hiệu ứng tại chỗ.
    """
    product = get_object_or_404(Product.objects.prefetch_related("colors"), pk=request.POST.get("product") or 0)
    as_json = _wants_json(request)

    def fail(msg, target):
        if as_json:
            return JsonResponse({"ok": False, "error": msg}, status=400)
        messages.error(request, msg)
        return redirect(target)

    if not product.can_buy_online:
        return fail("Sản phẩm này chưa mở bán online. Vui lòng đặt lịch tại tiệm.",
                    product.get_absolute_url() if product.is_published else "cart")
    color = None
    color_id = request.POST.get("color", "")
    if color_id.isdigit():
        color = product.colors.filter(pk=int(color_id)).first()
    size = request.POST.get("size", "").strip()
    if size and size not in product.sizes:
        return fail("Kích cỡ không hợp lệ.", product.get_absolute_url())
    try:
        qty = int(request.POST.get("quantity", "1"))
    except ValueError:
        qty = 1
    qty = max(1, min(qty, cart_store.MAX_QTY))
    if not cart_store.add(request, product, color, qty, size=size):
        return fail("Giỏ hàng đã đủ số dòng tối đa.", "cart")
    if as_json:
        return JsonResponse({"ok": True, "count": cart_store.count(request)})
    messages.success(request, f"Đã thêm “{product.name}” vào giỏ.")
    return redirect("cart")


@require_POST
def cart_remove_product(request):
    """Bỏ một sản phẩm khỏi giỏ (nút giỏ trên trang sản phẩm bấm lần hai). Trả JSON {ok, count}."""
    pid = request.POST.get("product", "")
    if pid.isdigit():
        cart_store.remove_product(request, int(pid))
    return JsonResponse({"ok": True, "count": cart_store.count(request)})


@require_POST
def cart_update(request):
    key = request.POST.get("key", "")
    try:
        qty = int(request.POST.get("quantity", "0"))
    except ValueError:
        qty = 0
    if request.POST.get("remove"):
        qty = 0
    cart_store.update(request, key, qty)
    return redirect("cart")


@never_cache
def checkout(request):
    lines, removed = cart_store.lines(request)
    if not lines:
        for name in removed:
            messages.warning(request, f"“{name}” không còn bán online nên đã được bỏ khỏi giỏ.")
        if not removed:
            messages.info(request, "Giỏ hàng đang trống.")
        return redirect("cart")
    account = current_account(request)
    initial = {}
    if account:
        initial = {"full_name": account.user.first_name, "phone": account.phone,
                   "email": account.user.email, "address": account.address}
    form = CheckoutForm(request.POST or None, initial=initial)
    if request.method == "POST" and not removed and form.is_valid():
        order = place_order(lines, form.cleaned_data, account)
        cart_store.clear(request)
        request.session["online_order_receipt"] = order.pk
        return redirect("checkout_success")
    for name in removed:
        messages.warning(request, f"“{name}” không còn bán online nên đã được bỏ khỏi giỏ. Vui lòng kiểm tra lại.")
    return render(request, "checkout.html", {"form": form, "lines": lines, "subtotal": cart_store.subtotal(lines)})


@never_cache
def checkout_success(request):
    pk = request.session.pop("online_order_receipt", None)
    if not pk:
        return redirect("cart")
    order = get_object_or_404(OnlineOrder.objects.prefetch_related("items"), pk=pk)
    return render(request, "checkout_success.html", {"order": order})


def track_order(request):
    """Tra cứu công khai bằng mã đơn + số điện thoại: đơn mua online (OD…) hoặc đơn may (DH…)."""
    from orders.models import TailoringOrder

    order = None
    tailoring = None
    not_found = False
    form = TrackOrderForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        code = form.cleaned_data["code"]
        pk = int(code[2:])
        phone = normalize_phone(form.cleaned_data["phone"])[-9:]
        if code.startswith("DH"):
            candidate = TailoringOrder.objects.select_related("customer").prefetch_related("items").filter(pk=pk).first()
            if candidate and normalize_phone(candidate.customer.phone)[-9:] == phone:
                tailoring = candidate
        else:
            candidate = OnlineOrder.objects.prefetch_related("items").filter(pk=pk).first()
            if candidate and normalize_phone(candidate.phone)[-9:] == phone:
                order = candidate
        not_found = order is None and tailoring is None
    return render(request, "track_order.html", {"form": form, "order": order, "tailoring": tailoring, "not_found": not_found})
