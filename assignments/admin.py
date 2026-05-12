from django.contrib import admin

from .models import AssignmentRequest, AssignmentResponse


class ResponseInline(admin.TabularInline):
    model = AssignmentResponse
    extra = 0


@admin.register(AssignmentRequest)
class AssignmentRequestAdmin(admin.ModelAdmin):
    list_display = ("title", "student", "created_at", "is_closed")
    inlines = [ResponseInline]


@admin.register(AssignmentResponse)
class AssignmentResponseAdmin(admin.ModelAdmin):
    list_display = ("request", "author", "created_at")
