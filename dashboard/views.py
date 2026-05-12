import json
import urllib.error
import urllib.request

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.models import User
from assignments.models import AssignmentRequest
from bookings.models import Booking
from forum.models import ForumComment
from resources.models import Resource


def home(request):
    return render(request, "dashboard/home.html")


def about_author(request):
    return render(request, "dashboard/about.html")


@login_required
def student_home(request):
    upcoming = (
        Booking.objects.filter(student=request.user, status=Booking.Status.APPROVED)
        .select_related("slot")
        .order_by("slot__start")[:5]
    )
    return render(request, "dashboard/student.html", {"upcoming_bookings": upcoming})


@login_required
def teacher_home(request):
    if not (request.user.is_staff or request.user.role in (User.Role.TEACHER, User.Role.ADMIN)):
        from django.shortcuts import redirect

        return redirect("dashboard:student_home")
    pending = AssignmentRequest.objects.filter(is_closed=False).count()
    pending_bookings = Booking.objects.filter(status=Booking.Status.PENDING).count()
    return render(
        request,
        "dashboard/teacher.html",
        {"pending_assignments": pending, "pending_bookings": pending_bookings},
    )


@login_required
def admin_home(request):
    if not (request.user.is_staff or request.user.role == User.Role.ADMIN):
        from django.shortcuts import redirect

        return redirect("dashboard:teacher_home")
    stats = {
        "students": User.objects.filter(role=User.Role.STUDENT).count(),
        "bookings": Booking.objects.count(),
        "resources": Resource.objects.count(),
        "forum_posts": ForumComment.objects.count(),
    }
    top_resources = Resource.objects.order_by("-download_count")[:5]
    recent_users = User.objects.order_by("-last_login")[:10]
    return render(
        request,
        "dashboard/admin.html",
        {"stats": stats, "top_resources": top_resources, "recent_users": recent_users},
    )


@login_required
def ai_chat(request):
    reply = ""
    if request.method == "POST":
        q = request.POST.get("message", "").strip()
        if settings.OPENAI_API_KEY and q:
            try:
                payload = {
                    "model": "gpt-4o-mini",
                    "messages": [
                        {
                            "role": "system",
                            "content": "You are MentorGlow, a concise helpful tutor for secondary/university students.",
                        },
                        {"role": "user", "content": q},
                    ],
                }
                req = urllib.request.Request(
                    "https://api.openai.com/v1/chat/completions",
                    data=json.dumps(payload).encode(),
                    headers={
                        "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = json.loads(resp.read().decode())
                reply = data["choices"][0]["message"]["content"]
            except (urllib.error.URLError, KeyError, IndexError, TimeoutError):
                reply = "The AI service is unavailable. Try again later."
        elif q:
            reply = "Set OPENAI_API_KEY in your environment to enable live AI answers. Demo response: break problems into small steps and verify each with examples."
    return render(request, "dashboard/ai_chat.html", {"reply": reply})


@login_required
def ai_feedback_demo(request):
    """Lightweight placeholder: returns heuristic tips without storing graded work."""
    tips = []
    text = ""
    if request.method == "POST":
        text = request.POST.get("text", "")
        if len(text) < 40:
            tips.append("Add more detail to your introduction.")
        if text and "." not in text:
            tips.append("Use clear sentences with punctuation.")
        if text and not tips:
            tips.append("Structure looks reasonable; add a short conclusion.")
    return render(request, "dashboard/ai_feedback.html", {"tips": tips, "original": text})
