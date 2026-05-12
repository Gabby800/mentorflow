from django.contrib import admin

from .models import AvailabilitySlot, Booking


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ("mentor", "start", "end", "is_cancelled")
    list_filter = ("is_cancelled",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("student", "slot", "status", "created_at")
    list_filter = ("status",)
    raw_id_fields = ("student", "slot")
    search_fields = ("student__email", "meeting_room_slug")
