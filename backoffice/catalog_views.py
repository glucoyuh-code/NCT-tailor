"""
Admin Panel — Sản phẩm & CMS.

/management/products/                 danh sách + lọc
/management/products/add/             thêm sản phẩm
/management/products/<pk>/edit/       sửa thông tin, màu, ảnh
/management/products/<pk>/visibility/ ẩn / hiện (POST)
/management/products/categories/      danh mục (thêm / sửa)
"""

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from catalog.models import Category, Product

from .catalog_forms import CategoryForm, ColorFormSet, ImageFormSet, ProductForm
from .permissions import role_required


@role_required("catalog")
def product_list(request):
    keyword = request.GET.get("q", "").strip()
    category = request.GET.get("category", "").strip()
    visibility = request.GET.get("visibility", "").strip()
    products = Product.objects.select_related("category").prefetch_related("images")
    if keyword:
        products = products.filter(Q(name__icontains=keyword) | Q(slug__icontains=keyword) | Q(description__icontains=keyword))
    if category.isdigit():
        products = products.filter(category_id=int(category))
    else:
        category = ""
    filters = {
        "visible": Q(is_visible=True, category__is_visible=True),
        "hidden": Q(is_visible=False) | Q(category__is_visible=False),
        "online": Q(sell_online=True),
        "no_price": Q(price__isnull=True),
    }
    if visibility in filters:
        products = products.filter(filters[visibility])
    else:
        visibility = ""
    page_obj = Paginator(products.order_by("category__sort_order", "sort_order", "pk"), 25).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "backoffice/products.html", {
        "products": page_obj.object_list, "page_obj": page_obj,
        "keyword": keyword, "selected_category": category, "selected_visibility": visibility,
        "categories": Category.objects.all(),
        "total": Product.objects.count(),
        "published": Product.objects.published().count(),
        "online": Product.objects.published().filter(sell_online=True).count(),
        "no_price": Product.objects.filter(price__isnull=True).count(),
        "filter_query": params.urlencode(),
    })


def _save_product(request, product):
    form = ProductForm(request.POST or None, instance=product)
    colors = ColorFormSet(request.POST or None, instance=product, prefix="colors")
    images = ImageFormSet(request.POST or None, request.FILES or None, instance=product, prefix="images")
    if request.method != "POST":
        return form, colors, images, None
    if not (form.is_valid() and colors.is_valid() and images.is_valid()):
        return form, colors, images, None
    with transaction.atomic():
        saved = form.save()
        colors.instance = saved
        colors.save()
        images.instance = saved
        new_images = images.save(commit=False)
        for obj in images.deleted_objects:
            if obj.image:
                obj.image.delete(save=False)
            obj.delete()
        for obj in new_images:
            obj.product = saved
            obj.save()
        if saved.is_visible and not saved.images.exists():
            transaction.set_rollback(True)
            form.add_error(None, "Sản phẩm đang hiển thị phải có ít nhất một ảnh. Thêm ảnh hoặc bỏ chọn “Hiển thị trên website”.")
            return form, colors, images, None
    return form, colors, images, saved


@role_required("catalog")
def product_create(request):
    form, colors, images, saved = _save_product(request, Product())
    if saved:
        messages.success(request, f"Đã thêm sản phẩm “{saved.name}”.")
        return redirect("backoffice:product_edit", pk=saved.pk)
    return render(request, "backoffice/product_form.html",
                  {"form": form, "colors": colors, "images": images, "product": None})


@role_required("catalog")
def product_edit(request, pk):
    product = get_object_or_404(Product.objects.select_related("category"), pk=pk)
    form, colors, images, saved = _save_product(request, product)
    if saved:
        messages.success(request, f"Đã lưu “{saved.name}”.")
        return redirect("backoffice:product_edit", pk=saved.pk)
    return render(request, "backoffice/product_form.html",
                  {"form": form, "colors": colors, "images": images, "product": product})


@role_required("catalog")
@require_POST
def product_toggle_visibility(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if not product.is_visible and not product.images.exists():
        messages.error(request, "Cần thêm ít nhất một ảnh trước khi hiển thị sản phẩm.")
    else:
        product.is_visible = not product.is_visible
        product.save(update_fields=["is_visible", "updated_at"])
        messages.success(request, f"“{product.name}” {'đang hiển thị' if product.is_visible else 'đã ẩn'} trên website.")
    return redirect(request.POST.get("next") or "backoffice:product_list")


@role_required("catalog")
def category_list(request, pk=None):
    category = get_object_or_404(Category, pk=pk) if pk else None
    form = CategoryForm(request.POST or None, instance=category)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        messages.success(request, f"Đã lưu danh mục “{saved.name}”.")
        return redirect("backoffice:category_list")
    return render(request, "backoffice/categories.html", {
        "form": form, "editing": category,
        "categories": Category.objects.annotate(
            n_products=Count("products"),
            n_visible=Count("products", filter=Q(products__is_visible=True)),
        ),
    })
