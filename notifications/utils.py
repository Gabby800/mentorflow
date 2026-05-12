from django.db.models import Q

from accounts.models import User

from .models import Notification


def notify_user(user, message, link=""):
    if not user or not getattr(user, "pk", None):
        return None
    return Notification.objects.create(user=user, message=message, link=link or "")


def notify_staff(message, link=""):
    qs = User.objects.filter(Q(role=User.Role.ADMIN) | Q(is_staff=True)).distinct()
    for u in qs:
        notify_user(u, message, link)
