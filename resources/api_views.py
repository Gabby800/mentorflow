from rest_framework import permissions, viewsets

from .models import Resource
from .serializers import ResourceSerializer


class ResourceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Resource.objects.all().select_related("category")
    serializer_class = ResourceSerializer
    permission_classes = [permissions.AllowAny]
