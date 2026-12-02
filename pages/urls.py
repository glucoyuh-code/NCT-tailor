
"""Đường dẫn của các trang NCT Tailor. Trang chủ là path rỗng, tức là /."""

from django.urls import path
from django.views.generic import RedirectView

from . import views
from backoffice import public_views
from accounts import views as account_views
from shop import views as shop_views
from support import views as support_views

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
# NCT Tailor có 3 dịch vụ: May đo cá nhân (gồm Bespoke), May đo theo nhóm,
# Chỉnh sửa & hậu mãi.
SERVICE_PAGES = [
    ("personal-tailoring", "personal_tailoring"),
    ("group-tailoring", "group_tailoring"),
    ("alterations", "alterations"),
]

# Địa chỉ cũ: Bespoke đã gộp vào May đo cá nhân; NCT không cho thuê trang phục.
LEGACY_SERVICE_REDIRECTS = [
    ("bespoke", "personal_tailoring"),
    ("rental", "personal_tailoring"),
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
    *[
        path(
            f"{slug}/",
            RedirectView.as_view(pattern_name=target, permanent=True),
        )
        for slug, target in LEGACY_SERVICE_REDIRECTS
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

    # Danh mục sản phẩm khác (Admin → Sản phẩm & CMS). /suits/ giữ đường dẫn cũ.
    path("products/<slug:category>/", views.product_list, name="product_category"),
    path("products/<slug:category>/<slug:slug>/", views.product_detail, name="product_detail"),
    path("products/<slug:category>/<slug:slug>/thu-do-ao/", views.tryon, name="product_tryon"),

    # Giỏ hàng
    path("cart/", shop_views.cart, name="cart"),
    path("cart/add/", shop_views.cart_add, name="cart_add"),
    path("cart/update/", shop_views.cart_update, name="cart_update"),
    path("checkout/", shop_views.checkout, name="checkout"),
    path("checkout/success/", shop_views.checkout_success, name="checkout_success"),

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
    path("track-order/", shop_views.track_order, name="track_order"),

    # Hỗ trợ khách hàng + chatbot
    path("support/", support_views.support_page, name="support"),
    path("api/chat/", support_views.chat_api, name="chat_api"),
    path("api/chat/handoff/", support_views.chat_handoff, name="chat_handoff"),

    # Tài khoản khách hàng (app accounts)
    path("account/", account_views.overview, name="account"),
    path("account/login/", account_views.login_view, name="account_login"),
    path("account/register/", account_views.register, name="account_register"),
    path("account/logout/", account_views.logout_view, name="account_logout"),
    path("account/profile/", account_views.profile, name="account_profile"),
    path("account/password/", account_views.change_password, name="account_password"),
    path("account/orders/", account_views.orders, name="account_orders"),
    path("account/orders/online/<int:pk>/", account_views.online_order_detail, name="account_order_online"),
    path("account/orders/tailoring/<int:pk>/", account_views.tailoring_order_detail, name="account_order_tailoring"),

    path(
        "search/",
        views.search,
        name="search",
    ),
]