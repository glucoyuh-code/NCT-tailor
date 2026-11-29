from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Xem và quản lý lịch hẹn tại /admin/."""

    list_display = ("date", "time", "name", "phone", "service", "people", "created_at")
    list_filter = ("date", "service")
    search_fields = ("name", "phone", "email")
