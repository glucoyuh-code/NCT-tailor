"""
Admin Panel — Đơn mua online (đặt từ giỏ hàng trên website).

/management/online-orders/          danh sách + lọc
/management/online-orders/<pk>/     chi tiết; cập nhật trạng thái, thanh toán, phí giao, ghi chú
"""

from decimal import Decimal

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from shop.models import OnlineOrder
from shop.services import change_payment, change_shipping_fee, change_status, log

from .permissions import role_required
from config.crypto import phone_match


@role_required("online_orders")
def online_order_list(request):
    keyword = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    payment = request.GET.get("payment", "").strip()
    orders = OnlineOrder.objects.prefetch_related("items")
    if status in dict(OnlineOrder.STATUS_CHOICES):
        orders = orders.filter(status=status)
    else:
        status = ""
    if payment in dict(OnlineOrder.PAYMENT_STATUS_CHOICES):
        orders = orders.filter(payment_status=payment)
    else:
        payment = ""
    if keyword:
        cond = Q(full_name__icontains=keyword) | phone_match(keyword) | Q(email__icontains=keyword)
        up = keyword.upper()
        if up.startswith("OD") and up[2:].isdigit():
            cond |= Q(pk=int(up[2:]))
        orders = orders.filter(cond)
    page_obj = Paginator(orders, 25).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "backoffice/online_orders.html", {
        "orders": page_obj.object_list, "page_obj": page_obj,
        "keyword": keyword, "selected_status": status, "selected_payment": payment,
        "status_choices": OnlineOrder.STATUS_CHOICES, "payment_choices": OnlineOrder.PAYMENT_STATUS_CHOICES,
        "pending_count": OnlineOrder.objects.filter(status=OnlineOrder.STATUS_PENDING).count(),
        "open_count": OnlineOrder.objects.filter(status__in=[OnlineOrder.STATUS_CONFIRMED, OnlineOrder.STATUS_SHIPPING, OnlineOrder.STATUS_READY]).count(),
        "total_count": OnlineOrder.objects.count(),
        "filter_query": params.urlencode(),
    })


@role_required("online_orders")
def online_order_detail(request, pk):
    order = get_object_or_404(OnlineOrder.objects.select_related("customer").prefetch_related("items__product", "events"), pk=pk)
    if request.method == "POST":
        action = request.POST.get("action", "")
        try:
            if action == "status":
                change_status(order, request.POST.get("status", ""), request.user, request.POST.get("cancel_reason", ""))
                messages.success(request, "Đã cập nhật trạng thái đơn.")
            elif action == "payment":
                change_payment(order, request.POST.get("payment_status", ""), request.user)
                messages.success(request, "Đã cập nhật thanh toán.")
            elif action == "shipping_fee":
                raw = request.POST.get("shipping_fee", "").replace(".", "").replace(",", "").replace(" ", "")
                if not raw.isdigit() or len(raw) > 9:
                    raise ValidationError("Phí giao hàng không hợp lệ (nhập số tiền VNĐ, ví dụ 30000).")
                fee = Decimal(raw)
                change_shipping_fee(order, fee, request.user)
                messages.success(request, "Đã cập nhật phí giao hàng.")
            elif action == "notes":
                order.staff_notes = request.POST.get("staff_notes", "")[:3000]
                order.save(update_fields=["staff_notes", "updated_at"])
                log(order, "Cập nhật ghi chú nội bộ", request.user)
                messages.success(request, "Đã lưu ghi chú.")
            else:
                raise ValidationError("Thao tác không hợp lệ.")
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
        return redirect("backoffice:online_order_detail", pk=order.pk)
    return render(request, "backoffice/online_order_detail.html", {
        "order": order,
        "next_statuses": order.next_statuses(),
        "payment_choices": [c for c in OnlineOrder.PAYMENT_STATUS_CHOICES if c[0] != order.payment_status],
    })
