from django.contrib import admin

from .models import SupportMessage, SupportThread


class MsgInline(admin.TabularInline):
    model = SupportMessage
    extra = 0


@admin.register(SupportThread)
class SupportThreadAdmin(admin.ModelAdmin):
    list_display = ("subject", "user", "is_open", "created_at")
    inlines = [MsgInline]
