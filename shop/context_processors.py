"""Số món trong giỏ hàng cho biểu tượng giỏ ở header (chỉ đọc session, không truy vấn DB)."""

from .cart import count


def cart(request):
    try:
        return {"cart_count": count(request)}
    except Exception:  # session hỏng / chưa có middleware: không làm hỏng trang
        return {"cart_count": 0}
