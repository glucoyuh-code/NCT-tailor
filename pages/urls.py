
"""Đường dẫn của các trang NCT Tailor. Trang chủ là path rỗng, tức là /."""

from django.urls import path
from django.views.generic import RedirectView

from . import content, views
from backoffice import public_views
from accounts import views as account_views
from shop import views as shop_views
from support import views as support_views

# Trang nội dung dùng chung template page.html
CONTENT_PAGES = [
    ("atelier", "atelier"),
    ("collections", "collections"),
    ("process", "process"),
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
    # Trang Thử đồ ảo riêng đã bỏ: thử đồ ảo nằm trên trang chi tiết sản phẩm.
    ("virtual-try-on", "suits"),
    # Trang Chất liệu vải riêng đã bỏ: việc chọn vải nằm trong Quy trình may đo.
    ("fabrics", "process"),
    # Trang Liên hệ và Blog đã bỏ.
    ("contact", "support"),
    ("journal", "home"),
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

    # Sản phẩm: danh mục có sẵn có đường dẫn ngắn (/suits/, /shirts/…) — pages/content.py → CATEGORIES.
    # Dữ liệu sản phẩm: database (Admin → Sản phẩm & CMS).
    *[
        p
        for cat, info in content.CATEGORIES.items()
        for p in (
            path(f"{cat}/", views.product_list, {"category": cat}, name=cat),
            path(f"{cat}/<slug:slug>/", views.product_detail, {"category": cat}, name=info["detail"]),
            # Địa chỉ cũ của trang thử đồ riêng → chuyển về popup trên trang chi tiết
            path(f"{cat}/<slug:slug>/thu-do-ao/", views.tryon, {"category": cat},
                 name=info["detail"].replace("_detail", "_tryon")),
        )
    ],

    # Thử đồ ảo AI (popup trên trang chi tiết mọi sản phẩm)
    path(
        "products/<slug:category>/<slug:slug>/thu-do-ao/tao-anh/",
        views.tryon_generate,
        name="product_tryon_generate",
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
    path("cart/remove-product/", shop_views.cart_remove_product, name="cart_remove_product"),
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