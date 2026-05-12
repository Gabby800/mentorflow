from django.urls import path

from . import views

app_name = "forum"

urlpatterns = [
    path("", views.ForumThreadListView.as_view(), name="list"),
    path("new/", views.ForumThreadCreateView.as_view(), name="create"),
    path("<int:pk>/", views.ForumThreadDetailView.as_view(), name="thread"),
    path("<int:pk>/comment/", views.add_comment, name="comment"),
    path("comment/<int:pk>/like/", views.like_comment, name="like"),
    path("comment/<int:pk>/report/", views.report_comment, name="report"),
    path("moderation/", views.ModerationQueueView.as_view(), name="moderation"),
    path("moderation/comment/<int:pk>/hide/", views.moderate_hide, name="moderate_hide"),
    path("moderation/report/<int:pk>/dismiss/", views.moderate_dismiss_report, name="moderate_dismiss"),
]
