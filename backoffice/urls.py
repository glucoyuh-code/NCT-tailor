from django.urls import path
from . import appointments, order_views, views

app_name = 'backoffice'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Khách hàng
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_create, name='customer_create'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),
    path('customers/<int:pk>/edit/', views.customer_edit, name='customer_edit'),

    # Yêu cầu dịch vụ
    path('requests/', views.service_request_list, name='service_request_list'),
    path('requests/add/', views.service_request_create, name='service_request_create'),
    path('requests/<int:pk>/', views.service_request_detail, name='service_request_detail'),

    # Lịch hẹn tư vấn tại cửa hàng
    path('appointments/', appointments.appointment_list, name='appointment_list'),
    path('appointments/add/', appointments.appointment_create, name='appointment_create'),
    path('appointments/slots/', appointments.appointment_slots, name='appointment_slots'),
    path('appointments/<int:pk>/', appointments.appointment_detail, name='appointment_detail'),

    # Đơn may
    path('orders/', order_views.tailoring_order_list, name='tailoring_order_list'),
    path('orders/add/', order_views.tailoring_order_create, name='tailoring_order_create'),
    path('orders/<int:pk>/', order_views.tailoring_order_detail, name='tailoring_order_detail'),
    path('orders/<int:pk>/edit/', order_views.tailoring_order_edit, name='tailoring_order_edit'),
]
