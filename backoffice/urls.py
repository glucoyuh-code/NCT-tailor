from django.urls import path
from . import account_views, aftercare_views, appointments, catalog_views, inventory_views, online_order_views, order_views, report_views, staff_views, support_views, views

app_name = 'backoffice'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Khách hàng
    path('customers/', views.customer_list, name='customer_list'),
    path('customers/add/', views.customer_create, name='customer_create'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),
    path('customers/<int:pk>/edit/', views.customer_edit, name='customer_edit'),
    path('customers/<int:pk>/account/', account_views.customer_account_action, name='customer_account_action'),
    path('accounts/', account_views.account_list, name='account_list'),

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

    # Chỉnh sửa & hậu mãi
    path('aftercare/', aftercare_views.ticket_list, name='aftercare_list'),
    path('aftercare/add/', aftercare_views.ticket_create, name='aftercare_create'),
    path('aftercare/<int:pk>/', aftercare_views.ticket_detail, name='aftercare_detail'),
    path('aftercare/<int:pk>/edit/', aftercare_views.ticket_edit, name='aftercare_edit'),

    # Hỗ trợ khách hàng
    path('support/', support_views.ticket_list, name='support_list'),
    path('support/<int:pk>/', support_views.ticket_detail, name='support_detail'),

    # Nhân sự & phân quyền
    path('staff/', staff_views.staff_list, name='staff_list'),
    path('staff/add/', staff_views.staff_create, name='staff_create'),
    path('staff/<int:pk>/', staff_views.staff_edit, name='staff_edit'),

    # Báo cáo & cài đặt
    path('reports/', report_views.reports, name='reports'),
    path('settings/', report_views.site_settings, name='site_settings'),

    # Sản phẩm & CMS
    path('products/', catalog_views.product_list, name='product_list'),
    path('products/add/', catalog_views.product_create, name='product_create'),
    path('products/categories/', catalog_views.category_list, name='category_list'),
    path('products/categories/<int:pk>/', catalog_views.category_list, name='category_edit'),
    path('products/<int:pk>/edit/', catalog_views.product_edit, name='product_edit'),
    path('products/<int:pk>/visibility/', catalog_views.product_toggle_visibility, name='product_toggle_visibility'),

    # Đơn mua online
    path('online-orders/', online_order_views.online_order_list, name='online_order_list'),
    path('online-orders/<int:pk>/', online_order_views.online_order_detail, name='online_order_detail'),

    # Kho vải
    path('fabrics/', inventory_views.fabric_list, name='fabric_list'),
    path('fabrics/add/', inventory_views.fabric_create, name='fabric_create'),
    path('fabrics/movements/', inventory_views.movement_list, name='fabric_movement_list'),
    path('fabrics/movements/add/', inventory_views.movement_create, name='fabric_movement_create'),
    path('fabrics/<int:pk>/', inventory_views.fabric_detail, name='fabric_detail'),
    path('fabrics/<int:pk>/edit/', inventory_views.fabric_edit, name='fabric_edit'),
    path('fabrics/<int:pk>/status/', inventory_views.fabric_toggle_status, name='fabric_toggle_status'),
    path('fabrics/<int:pk>/delete/', inventory_views.fabric_delete, name='fabric_delete'),
]
