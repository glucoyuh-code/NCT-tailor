"""Quyền của tài khoản đang đăng nhập, dùng để ẩn / hiện menu và nút trong Admin Panel."""

from .permissions import AREAS, can, primary_role_label


def nct_permissions(request):
    user = getattr(request, "user", None)
    if not user or not getattr(user, "is_staff", False):
        return {}
    return {
        "nct_can": {area: can(user, area) for area in AREAS},
        "nct_role": primary_role_label(user),
    }
