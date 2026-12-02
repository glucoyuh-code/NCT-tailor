
"""Đường dẫn của các trang NCT Tailor. Trang chủ là path rỗng, tức là /."""

from django.urls import path

from . import views
from backoffice import public_views

# Trang nội dung dùng chung template page.html
CONTENT_PAGES = [
    ("shirts", "shirts"),
    ("weddings", "weddings"),
    ("vests", "vests"),
    ("trousers", "trousers"),
    ("accessories", "accessories"),
    ("virtual-try-on", "virtual_try_on"),
    ("atelier", "atelier"),
    ("contact", "contact"),
    ("collections", "collections"),
    ("process", "process"),
    ("fabrics", "fabrics"),
    ("journal", "journal"),
    ("faqs", "faqs"),
    ("policies", "policies"),
]

# Trang dịch vụ có form đặt dịch vụ online riêng (backoffice/service_catalog.py)
SERVICE_PAGES = [
    ("bespoke", "bespoke"),
    ("rental", "rental"),
    ("alterations", "alterations"),
    ("personal-tailoring", "personal_tailoring"),
    ("group-tailoring", "group_tailoring"),
]

urlpatterns = [
    # Homepage
    path(
        "",
        views.home,
        name="home",
    ),

    # Các trang nội dung
    *[
        path(
            f"{slug}/",
            views.page,
            {"slug": slug},
            name=name,
        )
        for slug, name in CONTENT_PAGES
    ],

    # Trang dịch vụ: giới thiệu + form Đặt dịch vụ Online ngay trên trang
    *[
        path(
            f"{slug}/",
            public_views.service_page,
            {"slug": slug},
            name=name,
        )
        for slug, name in SERVICE_PAGES
    ],

    # Sản phẩm và Virtual Try-On
    path(
        "suits/",
        views.product_list,
        {"category": "suits", "title": "Suit"},
        name="suits",
    ),

    path(
        "suits/<slug:slug>/",
        views.product_detail,
        {"category": "suits"},
        name="suit_detail",
    ),

    path(
        "suits/<slug:slug>/thu-do-ao/",
        views.tryon,
        {"category": "suits"},
        name="suit_tryon",
    ),

    # Thử đồ ảo AI (popup trên trang chi tiết suit)
    path(
        "suits/<slug:slug>/thu-do-ao/tao-anh/",
        views.tryon_generate,
        {"category": "suits"},
        name="suit_tryon_generate",
    ),

    path(
        "thu-do-ao/ket-qua/<str:result_id>/",
        views.tryon_result,
        name="tryon_result",
    ),

    path(
        "thu-do-ao/ket-qua/<str:result_id>/xoa/",
        views.tryon_delete,
        name="tryon_delete",
    ),

    # Giỏ hàng
    path(
        "cart/",
        views.cart,
        name="cart",
    ),

    # Đặt lịch tư vấn tại cửa hàng - GIỮ NGUYÊN
    path(
        "appointment/",
        views.appointment,
        name="appointment",
    ),

    path(
        "api/booking/check/",
        views.booking_check,
        name="booking_check",
    ),

    path(
        "api/booking/create/",
        views.booking_create,
        name="booking_create",
    ),

    # Trang tổng quan Dịch vụ (Our Services) + form đặt nhanh
    path(
        "services/",
        public_views.public_service_request,
        name="services",
    ),

    # Địa chỉ cũ: GET chuyển sang /services/, POST vẫn nhận để không mất yêu cầu
    path(
        "service-request/",
        public_views.public_service_request,
        name="public_service_request",
    ),

    path(
        "service-request/success/",
        public_views.public_service_success,
        name="public_service_success",
    ),

    # Những chức năng còn lại
    path(
        "track-order/",
        views.track_order,
        name="track_order",
    ),

    path(
        "account/",
        views.account,
        name="account",
    ),

    path(
        "search/",
        views.search,
        name="search",
    ),
]