"""
Phân quyền Admin Panel theo vai trò (Django Group).

Vai trò:
- Quản lý (manager): toàn quyền, quản lý nhân sự, báo cáo, cài đặt.
- Nhân viên cửa hàng (store): khách hàng, yêu cầu, lịch hẹn, đơn may,
  chỉnh sửa & hậu mãi, đơn mua online, hỗ trợ, sản phẩm; XEM kho vải.
- Nhân viên kho (warehouse): kho vải (thêm/sửa vải, nhập/xuất/điều chỉnh).

Tài khoản superuser luôn được coi là Quản lý.
Tài khoản is_staff chưa gán vai trò: được dùng như nhân viên cửa hàng
(giữ nguyên quyền cũ) nhưng KHÔNG được nhập / xuất / điều chỉnh kho.
"""

from functools import wraps

from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import PermissionDenied

ROLE_MANAGER = "manager"
ROLE_STORE = "store"
ROLE_WAREHOUSE = "warehouse"

ROLE_GROUPS = {
    ROLE_MANAGER: "Quản lý",
    ROLE_STORE: "Nhân viên cửa hàng",
    ROLE_WAREHOUSE: "Nhân viên kho",
}
ROLE_CHOICES = list(ROLE_GROUPS.items())

# Khu vực → vai trò được phép.
AREAS = {
    "dashboard": {ROLE_MANAGER, ROLE_STORE, ROLE_WAREHOUSE},
    "store": {ROLE_MANAGER, ROLE_STORE},           # khách, yêu cầu, lịch hẹn, đơn may, hậu mãi, hỗ trợ
    "catalog": {ROLE_MANAGER, ROLE_STORE},
    "online_orders": {ROLE_MANAGER, ROLE_STORE},
    "inventory_view": {ROLE_MANAGER, ROLE_STORE, ROLE_WAREHOUSE},
    "inventory_manage": {ROLE_MANAGER, ROLE_WAREHOUSE},  # thêm/sửa vải, ngừng sử dụng
    "inventory_stock": {ROLE_MANAGER, ROLE_WAREHOUSE},   # nhập / xuất / điều chỉnh
    "staff": {ROLE_MANAGER},
    "reports": {ROLE_MANAGER},
    "settings": {ROLE_MANAGER},
}


def user_roles(user):
    """Tập vai trò của tài khoản (đã tính superuser và tài khoản cũ chưa gán vai trò)."""
    if not getattr(user, "is_authenticated", False) or not user.is_active or not user.is_staff:
        return set()
    if user.is_superuser:
        return {ROLE_MANAGER}
    cache = getattr(user, "_nct_roles", None)
    if cache is None:
        names = set(user.groups.values_list("name", flat=True))
        cache = {key for key, name in ROLE_GROUPS.items() if name in names}
        if not cache:
            cache = {"legacy"}
        user._nct_roles = cache
    return cache


def can(user, area):
    roles = user_roles(user)
    if "legacy" in roles:
        roles = {ROLE_STORE}
    return bool(roles & AREAS[area])


def primary_role_label(user):
    roles = user_roles(user)
    for key in (ROLE_MANAGER, ROLE_STORE, ROLE_WAREHOUSE):
        if key in roles:
            return ROLE_GROUPS[key]
    return "Chưa gán vai trò" if roles else ""


def role_required(area):
    """Bắt đăng nhập nhân viên + vai trò được phép; sai quyền → 403."""
    def decorator(view):
        @staff_member_required(login_url="/admin/login/")
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if not can(request.user, area):
                raise PermissionDenied("Tài khoản của bạn không có quyền truy cập chức năng này.")
            return view(request, *args, **kwargs)
        return wrapped
    return decorator
