from django.contrib import admin

from .models import SupportNote, SupportTicket


class NoteInline(admin.TabularInline):
    model = SupportNote
    extra = 0


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    list_display = ("code", "full_name", "phone", "topic", "source", "status", "created_at")
    list_filter = ("status", "topic", "source")
    inlines = [NoteInline]
