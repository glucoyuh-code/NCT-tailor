
from django.urls import path
from . import views


app_name = "backoffice"


urlpatterns = [
    # Dashboard
    path(
        "",
        views.dashboard,
        name="dashboard",
    ),

    # Khách hàng
    path(
        "customers/",
        views.customer_list,
        name="customer_list",
    ),

    path(
        "customers/add/",
        views.customer_create,
        name="customer_create",
    ),

    path(
        "customers/<int:pk>/",
        views.customer_detail,
        name="customer_detail",
    ),

    path(
        "customers/<int:pk>/edit/",
        views.customer_edit,
        name="customer_edit",
    ),

    # Yêu cầu dịch vụ
    path(
        "requests/",
        views.service_request_list,
        name="service_request_list",
    ),

    path(
        "requests/add/",
        views.service_request_create,
        name="service_request_create",
    ),

    path(
        "requests/<int:pk>/",
        views.service_request_detail,
        name="service_request_detail",
    ),
]
