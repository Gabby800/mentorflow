from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import Booking


@shared_task
def send_booking_reminders():
    """Email students whose approved sessions start in the next 2 hours."""
    window_start = timezone.now()
    window_end = window_start + timezone.timedelta(hours=2)
    qs = Booking.objects.filter(
        status=Booking.Status.APPROVED,
        slot__start__gte=window_start,
        slot__start__lte=window_end,
    ).select_related("student", "slot")
    for b in qs:
        try:
            send_mail(
                "Reminder: MentorGlow consultation soon",
                f"Hi {b.student.display_name},\n\nYour session starts at {b.slot.start}.\n",
                settings.DEFAULT_FROM_EMAIL,
                [b.student.email],
                fail_silently=True,
            )
        except Exception:
            continue
    return qs.count()
