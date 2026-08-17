from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source="user.username")

    class Meta:
        model = AuditLog
        fields = ("id", "user", "username", "method", "path", "status_code",
                  "ip_address", "duration_ms", "created_at")
