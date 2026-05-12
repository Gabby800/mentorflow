from django.contrib import admin

from .models import ForumComment, ForumLike, ForumReport, ForumThread


class CommentInline(admin.TabularInline):
    model = ForumComment
    fk_name = "thread"
    extra = 0


@admin.register(ForumThread)
class ForumThreadAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "created_at", "is_locked")
    inlines = [CommentInline]


@admin.register(ForumReport)
class ForumReportAdmin(admin.ModelAdmin):
    list_display = ("comment", "reporter", "status", "created_at")
    list_filter = ("status",)
