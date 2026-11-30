from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Xem và quản lý lịch hẹn tại /admin/."""

    list_display = ("date", "time", "name", "phone", "service", "people", "status", "source",
                    "customer", "service_request", "created_at")
    list_filter = ("status", "source", "date", "service")
    raw_id_fields = ("customer", "service_request")
    search_fields = ("name", "phone", "email")
