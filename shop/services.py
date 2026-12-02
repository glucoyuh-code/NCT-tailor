from django.core.exceptions import ValidationError
from django.db import transaction

from backoffice.models import Customer

from .models import OnlineOrder, OnlineOrderEvent, OnlineOrderItem


def _staff_name(user):
    if not user or not getattr(user, "is_authenticated", False):
        return "Khách (website)"
    return user.get_full_name() or user.get_username()


def log(order, message, user=None):
    OnlineOrderEvent.objects.create(
        order=order, message=message[:255],
        created_by=user if getattr(user, "is_authenticated", False) else None,
        created_by_name=_staff_name(user),
    )


@transaction.atomic
def place_order(cart_lines, data, account=None):
    """Tạo đơn từ giỏ hàng đã kiểm tra lại giá. Không tự ghép khách theo SĐT."""
    if not cart_lines:
        raise ValidationError("Giỏ hàng đang trống.")
    customer = Customer.objects.create(
        full_name=data["full_name"], phone=data["phone"], email=data.get("email") or "",
        address=data.get("address") or "", account=account,
    )
    subtotal = sum(line["unit_price"] * line["quantity"] for line in cart_lines)
    order = OnlineOrder.objects.create(
        customer=customer, full_name=data["full_name"], phone=data["phone"], email=data.get("email") or "",
        delivery_method=data["delivery_method"], address=data.get("address") or "",
        note=data.get("note") or "", payment_method=data["payment_method"], subtotal=subtotal,
    )
    for line in cart_lines:
        OnlineOrderItem.objects.create(
            order=order, product=line["product"], product_name=line["product"].name,
            color_name=line["color"].name if line["color"] else "",
            size=line.get("size", ""),
            unit_price=line["unit_price"], quantity=line["quantity"],
        )
    log(order, "Khách đặt đơn trên website")
    return order


@transaction.atomic
def change_status(order, new_status, user, cancel_reason=""):
    order = OnlineOrder.objects.select_for_update().get(pk=order.pk)
    allowed = dict(order.next_statuses())
    if new_status not in allowed:
        raise ValidationError(f"Không thể chuyển đơn từ “{order.get_status_display()}” sang trạng thái này.")
    if new_status == OnlineOrder.STATUS_CANCELLED:
        cancel_reason = " ".join((cancel_reason or "").split())
        if not cancel_reason:
            raise ValidationError("Vui lòng nhập lý do hủy đơn.")
        order.cancel_reason = cancel_reason
    if new_status == OnlineOrder.STATUS_COMPLETED and order.payment_status != OnlineOrder.PAYMENT_PAID:
        raise ValidationError("Đơn chỉ hoàn tất khi đã ghi nhận thanh toán.")
    old = order.get_status_display()
    order.status = new_status
    order.save(update_fields=["status", "cancel_reason", "updated_at"])
    log(order, f"Trạng thái: {old} → {order.get_status_display()}" + (f" (lý do: {cancel_reason})" if cancel_reason else ""), user)
    return order


@transaction.atomic
def change_payment(order, new_status, user):
    order = OnlineOrder.objects.select_for_update().get(pk=order.pk)
    if new_status not in dict(OnlineOrder.PAYMENT_STATUS_CHOICES) or new_status == order.payment_status:
        raise ValidationError("Trạng thái thanh toán không hợp lệ.")
    if new_status == OnlineOrder.PAYMENT_REFUNDED and order.payment_status != OnlineOrder.PAYMENT_PAID:
        raise ValidationError("Chỉ hoàn tiền cho đơn đã thanh toán.")
    if new_status == OnlineOrder.PAYMENT_PAID and order.status == OnlineOrder.STATUS_CANCELLED:
        raise ValidationError("Đơn đã hủy, không ghi nhận thanh toán.")
    if new_status == OnlineOrder.PAYMENT_UNPAID and order.status == OnlineOrder.STATUS_COMPLETED:
        raise ValidationError("Đơn đã hoàn tất, không chuyển về chưa thanh toán.")
    old = order.get_payment_status_display()
    order.payment_status = new_status
    order.save(update_fields=["payment_status", "updated_at"])
    log(order, f"Thanh toán: {old} → {order.get_payment_status_display()}", user)
    return order


@transaction.atomic
def change_shipping_fee(order, fee, user):
    order = OnlineOrder.objects.select_for_update().get(pk=order.pk)
    if order.status not in (OnlineOrder.STATUS_PENDING, OnlineOrder.STATUS_CONFIRMED):
        raise ValidationError("Chỉ sửa phí giao hàng trước khi giao.")
    if fee is None or fee < 0:
        raise ValidationError("Phí giao hàng không hợp lệ.")
    old = order.shipping_fee
    order.shipping_fee = fee
    order.save(update_fields=["shipping_fee", "updated_at"])
    log(order, f"Phí giao hàng: {int(old):,} → {int(fee):,} đ".replace(",", "."), user)
    return order
