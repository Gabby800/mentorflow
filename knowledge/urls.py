from django.urls import path

from . import views

app_name = "knowledge"

urlpatterns = [
    path("", views.KnowledgeListView.as_view(), name="list"),
    path("new/", views.KnowledgeCreateView.as_view(), name="create"),
    path("<int:pk>/", views.KnowledgeDetailView.as_view(), name="detail"),
    path("<int:pk>/bookmark/", views.toggle_bookmark, name="bookmark"),
]
