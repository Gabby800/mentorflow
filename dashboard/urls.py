from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about_author, name="about"),
    path("dashboard/student/", views.student_home, name="student_home"),
    path("dashboard/teacher/", views.teacher_home, name="teacher_home"),
    path("dashboard/admin/", views.admin_home, name="admin_home"),
    path("ai/chat/", views.ai_chat, name="ai_chat"),
    path("ai/feedback/", views.ai_feedback_demo, name="ai_feedback"),
]
