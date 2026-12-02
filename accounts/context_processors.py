"""Khách đã đăng nhập: dùng để điền sẵn form đặt lịch và đổi nhãn biểu tượng tài khoản."""

from .utils import current_account


def customer(request):
    return {"my_account": current_account(request)}
