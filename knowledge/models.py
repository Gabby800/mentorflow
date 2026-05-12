from django.conf import settings
from django.db import models


class KnowledgeCategory(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "Knowledge categories"

    def __str__(self):
        return self.name


class KnowledgeEntry(models.Model):
    subject = models.CharField(max_length=120)
    topic = models.CharField(max_length=200, blank=True)
    question = models.TextField()
    answer = models.TextField()
    category = models.ForeignKey(
        KnowledgeCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="entries"
    )
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    bookmarks = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name="bookmarked_knowledge"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.question[:60]
