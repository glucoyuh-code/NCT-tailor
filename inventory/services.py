"""
Mọi thay đổi tồn kho vải đi qua đây: khóa dòng vải, kiểm tra, ghi lịch sử,
cập nhật tồn — tất cả trong một transaction.

Quy tắc:
- Số mét > 0, tối đa 2 chữ số thập phân.
- Không xuất quá số đang có; tồn kho không bao giờ âm.
- Điều chỉnh tồn = nhập số tồn thực tế sau kiểm kê, bắt buộc có lý do.
- Vải ngừng sử dụng không nhập thêm (vẫn xuất / điều chỉnh để dùng nốt).
- Xuất cho đơn may: đơn phải đang thực hiện.
"""

from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Fabric, StockMovement

MAX_QUANTITY = Decimal("100000")
STEP = Decimal("0.01")


def to_meters(value, field="quantity", allow_zero=False):
    """Chuẩn hóa số mét; báo lỗi tiếng Việt nếu không hợp lệ."""
    try:
        number = Decimal(str(value).replace(",", ".").strip())
    except (InvalidOperation, ValueError):
        raise ValidationError({field: "Vui lòng nhập số mét hợp lệ, ví dụ 2.5."})
    if not number.is_finite():
        raise ValidationError({field: "Vui lòng nhập số mét hợp lệ, ví dụ 2.5."})
    if number != number.quantize(STEP):
        raise ValidationError({field: "Số mét chỉ có tối đa 2 chữ số thập phân."})
    if number < 0 or (number == 0 and not allow_zero):
        raise ValidationError({field: "Số mét phải lớn hơn 0." if not allow_zero else "Tồn kho không được âm."})
    if number > MAX_QUANTITY:
        raise ValidationError({field: "Số mét quá lớn, vui lòng kiểm tra lại."})
    return number.quantize(STEP)


def _user_name(user):
    if not user or not getattr(user, "is_authenticated", False):
        return ""
    return user.get_full_name() or user.get_username()


@transaction.atomic
def record_movement(*, fabric, movement_type, quantity, reason, user=None, order=None):
    """
    Ghi một giao dịch kho.

    movement_type: "in" | "out" | "adjust"
    quantity: số mét nhập / xuất; với "adjust" là SỐ TỒN THỰC TẾ mới.
    Trả về StockMovement đã lưu. Lỗi nghiệp vụ → ValidationError.
    """
    if movement_type not in dict(StockMovement.TYPE_CHOICES):
        raise ValidationError({"movement_type": "Loại giao dịch không hợp lệ."})

    reason = " ".join((reason or "").split())
    if not reason:
        raise ValidationError({"reason": "Vui lòng nhập lý do."})

    # Khóa dòng vải để hai thao tác cùng lúc không làm sai tồn.
    locked = Fabric.objects.select_for_update().get(pk=fabric.pk)
    before = locked.stock_quantity

    if movement_type == StockMovement.TYPE_ADJUST:
        target = to_meters(quantity, allow_zero=True)
        change = target - before
        if change == 0:
            raise ValidationError({"quantity": f"Tồn thực tế bằng tồn hiện tại ({before} m), không cần điều chỉnh."})
    else:
        amount = to_meters(quantity)
        change = amount if movement_type == StockMovement.TYPE_IN else -amount

    if movement_type == StockMovement.TYPE_IN and not locked.is_active:
        raise ValidationError({"fabric": "Vải đã ngừng sử dụng, không nhập thêm. Kích hoạt lại nếu cần nhập."})

    if order is not None and movement_type == StockMovement.TYPE_OUT and order.status != "active":
        raise ValidationError({"order": "Chỉ xuất vải cho đơn may đang thực hiện."})

    after = before + change
    if after < 0:
        raise ValidationError({
            "quantity": f"Không đủ vải: chỉ còn {before} m, không thể xuất {abs(change)} m.",
        })

    movement = StockMovement.objects.create(
        fabric=locked,
        movement_type=movement_type,
        change=change,
        balance_before=before,
        balance_after=after,
        reason=reason,
        order=order,
        created_by=user if getattr(user, "is_authenticated", False) else None,
        created_by_name=_user_name(user),
    )
    # update() thay vì save() để không ghi đè các trường khác đang được sửa song song.
    Fabric.objects.filter(pk=locked.pk).update(stock_quantity=after)
    fabric.stock_quantity = after
    return movement


def order_fabric_usage(order):
    """
    Tổng số mét đã xuất cho một đơn may theo từng vải
    (xuất trừ đi phần nhập trả lại có gắn đơn).
    """
    usage = {}
    for movement in order.fabric_movements.select_related("fabric"):
        if movement.movement_type == StockMovement.TYPE_ADJUST:
            continue
        entry = usage.setdefault(movement.fabric_id, {"fabric": movement.fabric, "meters": Decimal("0")})
        entry["meters"] -= movement.change  # xuất là âm → cộng vào lượng đã dùng
    return [e for e in usage.values() if e["meters"] != 0]


def exported_for_order(fabric, order):
    """Số mét vải này đã xuất (thuần) cho đơn — dùng để cảnh báo xuất trùng."""
    total = Decimal("0")
    for change in order.fabric_movements.filter(fabric=fabric).exclude(
        movement_type=StockMovement.TYPE_ADJUST
    ).values_list("change", flat=True):
        total -= change
    return total
