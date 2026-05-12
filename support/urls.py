from django.urls import path

from . import views

app_name = "support"

urlpatterns = [
    path("", views.SupportThreadListView.as_view(), name="list"),
    path("new/", views.SupportThreadCreateView.as_view(), name="create"),
    path("<int:pk>/", views.SupportThreadDetailView.as_view(), name="thread"),
    path("<int:pk>/reply/", views.reply_support, name="reply"),
]
