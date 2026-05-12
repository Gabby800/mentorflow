from rest_framework import permissions, viewsets

from .models import KnowledgeEntry
from .serializers import KnowledgeEntrySerializer


class KnowledgeEntryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = KnowledgeEntry.objects.all().select_related("category", "author")
    serializer_class = KnowledgeEntrySerializer
    permission_classes = [permissions.AllowAny]
