from django.contrib import admin

from .models import OnlineOrder, OnlineOrderItem


class ItemInline(admin.TabularInline):
    model = OnlineOrderItem
    extra = 0
    readonly_fields = ("product", "product_name", "color_name", "unit_price", "quantity")
    can_delete = False


@admin.register(OnlineOrder)
class OnlineOrderAdmin(admin.ModelAdmin):
    list_display = ("code", "full_name", "phone", "status", "payment_status", "created_at")
    list_filter = ("status", "payment_status")
    readonly_fields = ("subtotal", "created_at", "updated_at")
    inlines = [ItemInline]
