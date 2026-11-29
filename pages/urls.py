"""Đường dẫn của các trang NCT Tailor. Trang chủ là path rỗng, tức là /."""

from django.urls import path

from . import views

# Trang nội dung dùng chung template page.html: (slug trong URL, tên url).
CONTENT_PAGES = [
    ("shirts", "shirts"),
    ("weddings", "weddings"),
    ("vests", "vests"),
    ("trousers", "trousers"),
    ("accessories", "accessories"),
    ("bespoke", "bespoke"),
    ("rental", "rental"),
    ("alterations", "alterations"),
    ("personal-tailoring", "personal_tailoring"),
    ("group-tailoring", "group_tailoring"),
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

urlpatterns = [
    path("", views.home, name="home"),
    *[
        path(f"{slug}/", views.page, {"slug": slug}, name=name)
        for slug, name in CONTENT_PAGES
    ],
    path("suits/", views.product_list, {"category": "suits", "title": "Suit"}, name="suits"),
    path("suits/<slug:slug>/", views.product_detail, {"category": "suits"}, name="suit_detail"),
    path("suits/<slug:slug>/thu-do-ao/", views.tryon, {"category": "suits"}, name="suit_tryon"),
    path("cart/", views.cart, name="cart"),
    path("appointment/", views.appointment, name="appointment"),
    path("api/booking/check/", views.booking_check, name="booking_check"),
    path("api/booking/create/", views.booking_create, name="booking_create"),
    path("track-order/", views.track_order, name="track_order"),
    path("account/", views.account, name="account"),
    path("search/", views.search, name="search"),
]
