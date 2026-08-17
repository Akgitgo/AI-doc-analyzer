from rest_framework import viewsets, permissions

from common.permissions import IsManagerOrAbove
from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("user").all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsManagerOrAbove]
    filterset_fields = ["method", "status_code", "user"]
