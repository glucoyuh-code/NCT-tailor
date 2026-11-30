"""
Admin Panel — Nhân sự & phân quyền (chỉ Quản lý).

/management/staff/            danh sách tài khoản nhân viên + vai trò
/management/staff/add/        tạo tài khoản
/management/staff/<pk>/       sửa vai trò, trạng thái, mật khẩu

Quy tắc an toàn: không tự khóa / hạ quyền chính mình; luôn còn ít nhất một
Quản lý đang hoạt động; chỉ superuser mới sửa được tài khoản superuser.
"""

from django.contrib import messages
from django.contrib.auth import get_user_model, update_session_auth_hash
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .permissions import AREAS, ROLE_GROUPS, ROLE_MANAGER, primary_role_label, role_required, user_roles
from .staff_forms import StaffForm

User = get_user_model()

AREA_LABELS = [
    ("store", "Khách hàng, yêu cầu, lịch hẹn, đơn may, hậu mãi, hỗ trợ"),
    ("catalog", "Sản phẩm & CMS"),
    ("online_orders", "Đơn mua online"),
    ("inventory_view", "Xem kho vải"),
    ("inventory_manage", "Thêm / sửa / ngừng sử dụng vải"),
    ("inventory_stock", "Nhập / xuất / điều chỉnh tồn kho"),
    ("reports", "Báo cáo"),
    ("staff", "Nhân sự & phân quyền"),
    ("settings", "Cài đặt"),
]


def _current_role(user):
    roles = user_roles(user)
    for key in ROLE_GROUPS:
        if key in roles:
            return key
    return ""


def _active_managers():
    return [u for u in User.objects.filter(is_active=True, is_staff=True) if ROLE_MANAGER in user_roles(u)]


@role_required("staff")
def staff_list(request):
    users = User.objects.filter(is_staff=True).prefetch_related("groups").order_by("-is_active", "username")
    rows = [{"user": u, "role": primary_role_label(u) or "—"} for u in users]
    matrix = [(label, [key in AREAS[area] for key in ROLE_GROUPS]) for area, label in AREA_LABELS]
    return render(request, "backoffice/staff_list.html", {
        "rows": rows, "role_names": list(ROLE_GROUPS.values()), "matrix": matrix,
    })


def _apply(user, data):
    if data.get("password1"):
        user.set_password(data["password1"])
    user.first_name = data.get("first_name", "")
    user.email = data.get("email", "")
    user.is_active = data.get("is_active", False)
    user.is_staff = True
    user.save()
    user.groups.remove(*Group.objects.filter(name__in=ROLE_GROUPS.values()))
    user.groups.add(Group.objects.get_or_create(name=ROLE_GROUPS[data["role"]])[0])
    user._nct_roles = None


@role_required("staff")
def staff_create(request):
    form = StaffForm(request.POST or None, initial={"role": "store", "is_active": True})
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = User(username=form.cleaned_data["username"])
            _apply(user, form.cleaned_data)
        messages.success(request, f"Đã tạo tài khoản {user.username} ({ROLE_GROUPS[form.cleaned_data['role']]}).")
        return redirect("backoffice:staff_list")
    return render(request, "backoffice/staff_form.html", {"form": form, "target": None})


@role_required("staff")
def staff_edit(request, pk):
    target = get_object_or_404(User, pk=pk, is_staff=True)
    if target.is_superuser and not request.user.is_superuser:
        raise PermissionDenied("Chỉ superuser mới sửa được tài khoản superuser.")
    initial = {"username": target.username, "first_name": target.first_name, "email": target.email,
               "role": _current_role(target) or "store", "is_active": target.is_active}
    form = StaffForm(request.POST or None, instance=target, initial=initial)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        demoting = ROLE_MANAGER in user_roles(target) and (data["role"] != ROLE_MANAGER or not data["is_active"])
        if target == request.user and (not data["is_active"] or data["role"] != _current_role(target)):
            form.add_error(None, "Bạn không thể tự khóa hoặc đổi vai trò của chính mình.")
        elif target.is_superuser and data["role"] != ROLE_MANAGER:
            form.add_error("role", "Tài khoản superuser luôn có quyền Quản lý.")
        elif demoting and len(_active_managers()) <= 1:
            form.add_error(None, "Phải còn ít nhất một Quản lý đang hoạt động.")
        else:
            with transaction.atomic():
                _apply(target, data)
            if target == request.user and data.get("password1"):
                update_session_auth_hash(request, target)
            messages.success(request, f"Đã cập nhật {target.username}.")
            return redirect("backoffice:staff_list")
    return render(request, "backoffice/staff_form.html", {"form": form, "target": target})
