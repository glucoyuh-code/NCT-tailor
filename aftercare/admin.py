from django.contrib import admin

from .models import AlterationTicket


@admin.register(AlterationTicket)
class AlterationTicketAdmin(admin.ModelAdmin):
    list_display = ("code", "customer", "garment", "status", "fee_type", "fee_amount", "received_date")
    list_filter = ("status", "fee_type")
    readonly_fields = ("fee_confirmed_by", "fee_confirmed_by_name", "fee_confirmed_at", "delivered_at")
