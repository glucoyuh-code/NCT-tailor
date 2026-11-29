from django.contrib import admin

from .models import Customer, ServiceRequest


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("customer_code", "full_name", "phone", "email", "created_at")
    search_fields = ("full_name", "phone", "email")


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = (
        "request_code", "customer", "service_type",
        "preferred_date", "source", "status", "created_at",
    )
    list_filter = ("service_type", "status", "source")
    search_fields = ("customer__full_name", "customer__phone", "product_name")
    list_select_related = ("customer",)
    readonly_fields = ("created_at", "updated_at")
