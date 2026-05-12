from django.contrib import admin

from .models import KnowledgeCategory, KnowledgeEntry


@admin.register(KnowledgeCategory)
class KnowledgeCategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("name",)}


@admin.register(KnowledgeEntry)
class KnowledgeEntryAdmin(admin.ModelAdmin):
    list_display = ("subject", "topic", "created_at")
    search_fields = ("question", "answer", "topic", "subject")
