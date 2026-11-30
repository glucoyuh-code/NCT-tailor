
from django.contrib import admin

from .models import TailoringOrder, TailoringOrderItem


class TailoringOrderItemInline(admin.TabularInline):
    model = TailoringOrderItem
    extra = 1
    fields = (
        "product_type",
        "description",
        "fabric_name",
        "fabric",
        "quantity",
        "unit_price",
        "notes",
    )


@admin.register(TailoringOrder)
class TailoringOrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_code_display",
        "customer",
        "stage",
        "status",
        "expected_delivery_date",
        "total_amount_display",
        "created_at",
    )

    list_filter = (
        "stage",
        "status",
        "created_at",
    )

    search_fields = (
        "customer__full_name",
        "customer__phone",
        "service_request__product_name",
    )

    autocomplete_fields = (
        "customer",
        "service_request",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = [TailoringOrderItemInline]

    fieldsets = (
        (
            "Thông tin đơn may",
            {
                "fields": (
                    "customer",
                    "service_request",
                    "stage",
                    "status",
                )
            },
        ),
        (
            "Số đo & thiết kế",
            {
                "fields": (
                    "measurement_snapshot",
                    "design_notes",
                )
            },
        ),
        (
            "Bàn giao & giá trị đơn",
            {
                "fields": (
                    "expected_delivery_date",
                    "actual_delivery_date",
                    "discount",
                )
            },
        ),
        (
            "Thông tin nội bộ",
            {
                "fields": (
                    "staff_notes",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Mã đơn")
    def order_code_display(self, obj):
        return obj.order_code

    @admin.display(description="Tổng tiền")
    def total_amount_display(self, obj):
        return f"{obj.total_amount:,.0f} đ"
