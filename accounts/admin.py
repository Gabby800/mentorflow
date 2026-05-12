from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import EmailVerificationToken, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ("email",)
    list_display = ("email", "username", "role", "is_staff", "is_email_verified", "date_joined")
    list_filter = ("role", "is_staff", "is_email_verified")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("MentorGlow profile", {"fields": ("phone", "school", "role", "is_email_verified", "avatar")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "username", "password1", "password2", "phone", "school", "role"),
            },
        ),
    )


@admin.register(EmailVerificationToken)
class EmailVerificationTokenAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at", "consumed_at")
    raw_id_fields = ("user",)
