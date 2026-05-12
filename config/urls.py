from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from knowledge.api_views import KnowledgeEntryViewSet
from resources.api_views import ResourceViewSet

router = DefaultRouter()
router.register(r"resources", ResourceViewSet, basename="api-resource")
router.register(r"qa", KnowledgeEntryViewSet, basename="api-qa")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include("dashboard.urls")),
    path("", include("accounts.urls")),
    path("bookings/", include("bookings.urls")),
    path("assignments/", include("assignments.urls")),
    path("library/", include("resources.urls")),
    path("qa/", include("knowledge.urls")),
    path("forum/", include("forum.urls")),
    path("learn/", include("learning.urls")),
    path("support/", include("support.urls")),
    path("notifications/", include("notifications.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "MentorGlow Admin"
admin.site.site_title = "MentorGlow"
