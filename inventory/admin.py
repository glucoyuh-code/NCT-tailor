from django.contrib import admin

from .models import Fabric, StockMovement


@admin.register(Fabric)
class FabricAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "material", "color", "supplier", "stock_quantity", "status")
    list_filter = ("status", "material")
    search_fields = ("code", "name", "color", "supplier")
    readonly_fields = ("stock_quantity", "created_at", "updated_at")

    def has_delete_permission(self, request, obj=None):
        # Không xóa cứng vải đã có giao dịch — dùng trạng thái Ngừng sử dụng.
        if obj is not None and not obj.can_hard_delete:
            return False
        return super().has_delete_permission(request, obj)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    """Lịch sử kho chỉ để xem: thêm giao dịch qua Admin Panel /management/fabrics/."""

    list_display = ("code", "created_at", "fabric", "movement_type", "change", "balance_after", "order", "created_by_name")
    list_filter = ("movement_type",)
    search_fields = ("fabric__code", "fabric__name", "reason")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
