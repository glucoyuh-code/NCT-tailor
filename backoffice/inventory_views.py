"""
Admin Panel — Kho vải.

/management/fabrics/                      danh sách + chỉ số + lọc
/management/fabrics/add/                  thêm vải
/management/fabrics/<pk>/                 chi tiết + phiếu kho nhanh + lịch sử
/management/fabrics/<pk>/edit/            sửa thông tin (không sửa tồn)
/management/fabrics/<pk>/status/          ngừng / kích hoạt lại (POST)
/management/fabrics/<pk>/delete/          xóa hẳn — chỉ khi chưa có giao dịch (POST)
/management/fabrics/movements/            lịch sử giao dịch toàn kho
/management/fabrics/movements/add/        lập phiếu nhập / xuất / điều chỉnh
"""

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from inventory.models import Fabric, StockMovement
from inventory.services import record_movement
from orders.models import TailoringOrder

from .inventory_forms import FabricForm, MovementForm

LEVEL_FILTERS = {
    Fabric.LEVEL_OK: "in_stock",
    Fabric.LEVEL_LOW: "low_stock",
    Fabric.LEVEL_OUT: "out_of_stock",
}


def inventory_summary():
    """Chỉ số kho (chỉ tính vải đang sử dụng). Dùng ở trang Kho vải và Dashboard."""
    active = Fabric.objects.active()
    return {
        "fabric_total": active.count(),
        "fabric_low": active.low_stock().count(),
        "fabric_out": active.out_of_stock().count(),
        "fabric_discontinued": Fabric.objects.filter(status=Fabric.STATUS_DISCONTINUED).count(),
    }


def _query_string(request, drop=("page",)):
    params = request.GET.copy()
    for key in drop:
        params.pop(key, None)
    return params.urlencode()


# ------------------------------------------------------------------ danh mục

@staff_member_required(login_url="/admin/login/")
def fabric_list(request):
    keyword = request.GET.get("q", "").strip()
    material = request.GET.get("material", "").strip()
    level = request.GET.get("level", "").strip()
    status = request.GET.get("status", "").strip()

    fabrics = Fabric.objects.all()
    if keyword:
        fabrics = fabrics.filter(
            Q(code__icontains=keyword) | Q(name__icontains=keyword)
            | Q(color__icontains=keyword) | Q(supplier__icontains=keyword)
            | Q(material__icontains=keyword)
        )
    if material:
        fabrics = fabrics.filter(material__iexact=material)
    if level in LEVEL_FILTERS:
        fabrics = getattr(fabrics, LEVEL_FILTERS[level])()
    else:
        level = ""
    if status in dict(Fabric.STATUS_CHOICES):
        fabrics = fabrics.filter(status=status)
    else:
        status = ""

    page_obj = Paginator(fabrics.order_by("code"), 25).get_page(request.GET.get("page"))
    return render(request, "backoffice/fabrics.html", {
        **inventory_summary(),
        "fabrics": page_obj.object_list,
        "page_obj": page_obj,
        "keyword": keyword,
        "selected_material": material,
        "selected_level": level,
        "selected_status": status,
        "materials": Fabric.objects.order_by("material").values_list("material", flat=True).distinct(),
        "level_choices": Fabric.LEVEL_CHOICES,
        "status_choices": Fabric.STATUS_CHOICES,
        "filter_query": _query_string(request),
        "is_filtered": any([keyword, material, level, status]),
    })


@staff_member_required(login_url="/admin/login/")
def fabric_create(request):
    form = FabricForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            fabric = form.save()
            opening = form.cleaned_data["initial_stock"]
            if opening > 0:
                record_movement(
                    fabric=fabric, movement_type=StockMovement.TYPE_IN, quantity=opening,
                    reason="Tồn đầu kỳ khi tạo vải", user=request.user,
                )
        messages.success(request, f"Đã thêm vải {fabric.code}.")
        return redirect("backoffice:fabric_detail", pk=fabric.pk)
    return render(request, "backoffice/fabric_form.html", {"form": form, "fabric": None, "materials": _materials()})


@staff_member_required(login_url="/admin/login/")
def fabric_edit(request, pk):
    fabric = get_object_or_404(Fabric, pk=pk)
    form = FabricForm(request.POST or None, request.FILES or None, instance=fabric)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"Đã cập nhật vải {fabric.code}.")
        return redirect("backoffice:fabric_detail", pk=fabric.pk)
    return render(request, "backoffice/fabric_form.html", {"form": form, "fabric": fabric, "materials": _materials()})


def _materials():
    return Fabric.objects.order_by("material").values_list("material", flat=True).distinct()


@staff_member_required(login_url="/admin/login/")
def fabric_detail(request, pk):
    fabric = get_object_or_404(Fabric, pk=pk)
    movements = fabric.movements.select_related("order", "order__customer", "created_by")
    page_obj = Paginator(movements, 20).get_page(request.GET.get("page"))
    form = MovementForm(initial={"fabric": fabric.pk, "movement_type": StockMovement.TYPE_IN if fabric.is_active else StockMovement.TYPE_OUT})
    return render(request, "backoffice/fabric_detail.html", {
        "fabric": fabric,
        "movements": page_obj.object_list,
        "page_obj": page_obj,
        "form": form,
        "orders_using": fabric.order_items.select_related("order", "order__customer").order_by("-order__created_at")[:10],
    })


@staff_member_required(login_url="/admin/login/")
@require_POST
def fabric_toggle_status(request, pk):
    fabric = get_object_or_404(Fabric, pk=pk)
    if fabric.is_active:
        fabric.status = Fabric.STATUS_DISCONTINUED
        messages.success(request, f"Đã chuyển {fabric.code} sang Ngừng sử dụng. Lịch sử kho được giữ nguyên.")
    else:
        fabric.status = Fabric.STATUS_ACTIVE
        messages.success(request, f"Đã kích hoạt lại {fabric.code}.")
    fabric.save(update_fields=["status", "updated_at"])
    return redirect("backoffice:fabric_detail", pk=fabric.pk)


@staff_member_required(login_url="/admin/login/")
@require_POST
def fabric_delete(request, pk):
    fabric = get_object_or_404(Fabric, pk=pk)
    if not fabric.can_hard_delete:
        messages.error(request, f"{fabric.code} đã có giao dịch kho hoặc gắn với đơn may nên không thể xóa. Hãy chuyển sang Ngừng sử dụng.")
        return redirect("backoffice:fabric_detail", pk=fabric.pk)
    code = fabric.code
    if fabric.image:
        fabric.image.delete(save=False)
    fabric.delete()
    messages.success(request, f"Đã xóa vải {code} (chưa từng phát sinh giao dịch).")
    return redirect("backoffice:fabric_list")


# ------------------------------------------------------------------ phiếu kho

@staff_member_required(login_url="/admin/login/")
def movement_create(request):
    if request.method == "POST":
        form = MovementForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            try:
                movement = record_movement(
                    fabric=data["fabric"], movement_type=data["movement_type"],
                    quantity=data["quantity"], reason=data["reason"],
                    user=request.user, order=data.get("order"),
                )
            except ValidationError as exc:
                for field, errors in exc.message_dict.items():
                    form.add_error(field if field in form.fields else None, errors)
            else:
                messages.success(
                    request,
                    f"{movement.get_movement_type_display()} {movement.quantity} m vải {movement.fabric.code}. "
                    f"Tồn còn {movement.balance_after} m.",
                )
                next_url = request.POST.get("next", "")
                if next_url == "order" and movement.order_id:
                    return redirect("backoffice:tailoring_order_detail", pk=movement.order_id)
                return redirect("backoffice:fabric_detail", pk=movement.fabric_id)
    else:
        initial = {}
        for key in ("fabric", "order"):
            value = request.GET.get(key, "")
            if value.isdigit():
                initial[key] = int(value)
        kind = request.GET.get("type", "")
        if kind in dict(StockMovement.TYPE_CHOICES):
            initial["movement_type"] = kind
        if "order" in initial and "movement_type" not in initial:
            initial["movement_type"] = StockMovement.TYPE_OUT
        form = MovementForm(initial=initial)

    order = None
    order_id = form["order"].value()
    if str(order_id or "").isdigit():
        order = TailoringOrder.objects.select_related("customer").prefetch_related("items__fabric").filter(pk=int(order_id)).first()
    return render(request, "backoffice/fabric_movement_form.html", {
        "form": form,
        "order": order,
        "next": request.POST.get("next") if request.method == "POST" else ("order" if request.GET.get("order") else ""),
        "fabrics": Fabric.objects.all(),
    })


@staff_member_required(login_url="/admin/login/")
def movement_list(request):
    kind = request.GET.get("type", "").strip()
    keyword = request.GET.get("q", "").strip()
    movements = StockMovement.objects.select_related("fabric", "order", "order__customer", "created_by")
    if kind in dict(StockMovement.TYPE_CHOICES):
        movements = movements.filter(movement_type=kind)
    else:
        kind = ""
    if keyword:
        conditions = (Q(fabric__code__icontains=keyword) | Q(fabric__name__icontains=keyword)
                      | Q(reason__icontains=keyword) | Q(created_by_name__icontains=keyword))
        upper = keyword.upper()
        if upper.startswith("DH") and upper[2:].isdigit():
            conditions |= Q(order_id=int(upper[2:]))
        if upper.startswith("PK") and upper[2:].isdigit():
            conditions |= Q(pk=int(upper[2:]))
        movements = movements.filter(conditions)
    page_obj = Paginator(movements, 30).get_page(request.GET.get("page"))
    return render(request, "backoffice/fabric_movements.html", {
        "movements": page_obj.object_list,
        "page_obj": page_obj,
        "selected_type": kind,
        "keyword": keyword,
        "type_choices": StockMovement.TYPE_CHOICES,
        "filter_query": _query_string(request),
    })
