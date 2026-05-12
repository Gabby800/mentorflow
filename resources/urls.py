from django.urls import path

from . import views

app_name = "resources"

urlpatterns = [
    path("", views.ResourceListView.as_view(), name="list"),
    path("<int:pk>/", views.ResourceDetailView.as_view(), name="detail"),
    path("<int:pk>/download/", views.resource_download, name="download"),
    path("upload/", views.ResourceUploadView.as_view(), name="upload"),
    path("categories/new/", views.CategoryCreateView.as_view(), name="category_create"),
]
