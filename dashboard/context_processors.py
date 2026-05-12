from django.conf import settings

from notifications.models import Notification


def notification_badge(request):
    ctx = {"WHATSAPP_SUPPORT_NUMBER": getattr(settings, "WHATSAPP_SUPPORT_NUMBER", "") or ""}
    if not request.user.is_authenticated:
        ctx["unread_notifications"] = 0
        return ctx
    ctx["unread_notifications"] = Notification.objects.filter(user=request.user, is_read=False).count()
    return ctx
