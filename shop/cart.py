"""
Giỏ hàng lưu trong session: {"<product_id>:<color_id|0>": số lượng}.
Giá luôn lấy lại từ database khi hiển thị và khi đặt hàng — không tin dữ liệu
từ trình duyệt.
"""

from decimal import Decimal

from catalog.models import Product

SESSION_KEY = "nct_cart"
MAX_QTY = 10
MAX_LINES = 20


def _raw(request):
    data = request.session.get(SESSION_KEY)
    return data if isinstance(data, dict) else {}


def _save(request, data):
    request.session[SESSION_KEY] = data
    request.session.modified = True


def add(request, product, color=None, quantity=1):
    data = _raw(request)
    key = f"{product.pk}:{color.pk if color else 0}"
    if key not in data and len(data) >= MAX_LINES:
        return False
    data[key] = min(int(data.get(key, 0)) + quantity, MAX_QTY)
    _save(request, data)
    return True


def update(request, key, quantity):
    data = _raw(request)
    if key in data:
        if quantity <= 0:
            data.pop(key)
        else:
            data[key] = min(quantity, MAX_QTY)
        _save(request, data)


def clear(request):
    request.session.pop(SESSION_KEY, None)


def count(request):
    return sum(int(v) for v in _raw(request).values() if str(v).isdigit())


def lines(request):
    """
    Dòng giỏ hàng hợp lệ (sản phẩm còn bán online, giá hiện tại).
    Trả về (lines, removed_names): sản phẩm không còn bán bị loại khỏi giỏ.
    """
    data = _raw(request)
    parsed = {}
    for key, qty in data.items():
        try:
            pid, cid = (int(x) for x in key.split(":"))
            qty = int(qty)
        except (ValueError, AttributeError):
            continue
        if qty > 0:
            parsed[key] = (pid, cid, min(qty, MAX_QTY))
    products = {
        p.pk: p for p in Product.objects.filter(pk__in={v[0] for v in parsed.values()})
        .select_related("category").prefetch_related("colors", "images")
    }
    result, removed, keep = [], [], {}
    for key, (pid, cid, qty) in parsed.items():
        product = products.get(pid)
        if product is None or not product.can_buy_online:
            if product is not None:
                removed.append(product.name)
            continue
        color = next((c for c in product.colors.all() if c.pk == cid), None)
        image = next((i for i in product.images.all() if color and i.color_id == color.pk), None) \
            or next(iter(product.images.all()), None)
        result.append({
            "key": key, "product": product, "color": color, "quantity": qty,
            "unit_price": product.price, "line_total": product.price * qty,
            "image": image.url if image else "",
        })
        keep[key] = qty
    if keep != data:
        _save(request, keep)
    return result, removed


def subtotal(cart_lines):
    return sum((line["line_total"] for line in cart_lines), Decimal("0"))
