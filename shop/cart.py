"""
Giỏ hàng lưu trong session: {"<product_id>:<color_id|0>[:<size>]": số lượng}.
Size để trống khi khách thêm nhanh từ trang danh sách (tiệm xác nhận khi gọi lại).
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


def _key(product, color, size):
    key = f"{product.pk}:{color.pk if color else 0}"
    return f"{key}:{size}" if size else key


def add(request, product, color=None, quantity=1, size=""):
    data = _raw(request)
    key = _key(product, color, size)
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


def remove_product(request, product_id):
    """Bỏ mọi dòng của một sản phẩm (mọi màu, mọi size) khỏi giỏ."""
    data = _raw(request)
    keep = {k: v for k, v in data.items() if k.split(":")[0] != str(product_id)}
    if keep != data:
        _save(request, keep)


def product_ids(request):
    """Id các sản phẩm đang có trong giỏ (để hiện trạng thái nút giỏ trên trang sản phẩm)."""
    ids = set()
    for key in _raw(request):
        head = key.split(":")[0]
        if head.isdigit():
            ids.add(int(head))
    return ids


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
            parts = key.split(":")
            pid, cid = int(parts[0]), int(parts[1])
            size = parts[2] if len(parts) > 2 else ""
            qty = int(qty)
        except (ValueError, AttributeError, IndexError):
            continue
        if qty > 0:
            parsed[key] = (pid, cid, size, min(qty, MAX_QTY))
    products = {
        p.pk: p for p in Product.objects.filter(pk__in={v[0] for v in parsed.values()})
        .select_related("category").prefetch_related("colors", "images")
    }
    result, removed, keep = [], [], {}
    for key, (pid, cid, size, qty) in parsed.items():
        product = products.get(pid)
        if product is not None and size and size not in product.sizes:
            continue  # size không còn hợp lệ (tiệm đổi kiểu size) → bỏ dòng
        if product is None or not product.can_buy_online:
            if product is not None:
                removed.append(product.name)
            continue
        color = next((c for c in product.colors.all() if c.pk == cid), None)
        image = next((i for i in product.images.all() if color and i.color_id == color.pk), None) \
            or next(iter(product.images.all()), None)
        result.append({
            "key": key, "product": product, "color": color, "size": size, "quantity": qty,
            "unit_price": product.price, "line_total": product.price * qty,
            "image": image.url if image else "",
        })
        keep[key] = qty
    if keep != data:
        _save(request, keep)
    return result, removed


def subtotal(cart_lines):
    return sum((line["line_total"] for line in cart_lines), Decimal("0"))
