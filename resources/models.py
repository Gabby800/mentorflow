from django.conf import settings
from django.db import models


def resource_upload_to(instance, filename):
    return f"library/{instance.category.slug if instance.category else 'misc'}/{filename}"


class ResourceCategory(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "Resource categories"

    def __str__(self):
        return self.name


class Resource(models.Model):
    class Kind(models.TextChoices):
        TEXTBOOK = "textbook", "Textbook"
        PAST_PAPER = "past_paper", "Past questions"
        NOTES = "notes", "Lecture notes"
        VIDEO = "video", "Video"
        OTHER = "other", "Other"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        ResourceCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name="resources"
    )
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.OTHER)
    file = models.FileField(upload_to=resource_upload_to, blank=True, null=True)
    external_url = models.URLField(blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    download_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
