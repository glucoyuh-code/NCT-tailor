"""Đường dẫn của các trang NCT Tailor. Trang chủ là path rỗng, tức là /."""

from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("suits/", views.page, {"slug": "suits"}, name="suits"),
    path("shirts/", views.page, {"slug": "shirts"}, name="shirts"),
    path("weddings/", views.page, {"slug": "weddings"}, name="weddings"),
    path("bespoke/", views.page, {"slug": "bespoke"}, name="bespoke"),
    path("atelier/", views.page, {"slug": "atelier"}, name="atelier"),
    path("alterations/", views.page, {"slug": "alterations"}, name="alterations"),
    path("faqs/", views.page, {"slug": "faqs"}, name="faqs"),
    path("appointment/", views.appointment, name="appointment"),
    path("track-order/", views.track_order, name="track_order"),
    path("account/", views.account, name="account"),
    path("search/", views.search, name="search"),
]
