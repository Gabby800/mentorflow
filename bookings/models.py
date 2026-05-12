import secrets

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone


class AvailabilitySlot(models.Model):
    """A bookable window created by staff."""

    mentor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="availability_slots",
        limit_choices_to=Q(role="teacher") | Q(role="admin") | Q(is_staff=True),
    )
    start = models.DateTimeField()
    end = models.DateTimeField()
    title = models.CharField(max_length=200, blank=True)
    is_cancelled = models.BooleanField(default=False)

    class Meta:
        ordering = ["start"]
        indexes = [
            models.Index(fields=["start", "end"]),
        ]

    def __str__(self):
        return f"{self.start}–{self.end} ({self.mentor})"

    @property
    def is_past(self):
        return self.end < timezone.now()


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending approval"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled by student"
        COMPLETED = "completed", "Completed"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings"
    )
    slot = models.ForeignKey(AvailabilitySlot, on_delete=models.CASCADE, related_name="bookings")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    student_notes = models.TextField(blank=True)
    staff_notes = models.TextField(blank=True)
    meeting_room_slug = models.CharField(max_length=80, blank=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.student} → {self.slot}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.status == self.Status.APPROVED and not self.meeting_room_slug:
            self.meeting_room_slug = f"MentorGlow-{self.pk}-{secrets.token_hex(4)}"
            super().save(update_fields=["meeting_room_slug"])
