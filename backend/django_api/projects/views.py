from django.db.models import Q
from rest_framework import viewsets, permissions

from common.permissions import IsOwnerOrManager
from .models import Project
from .serializers import ProjectSerializer


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrManager]
    filterset_fields = ["is_archived"]
    search_fields = ["name", "description"]

    def get_queryset(self):
        user = self.request.user
        if user.is_manager_or_above:
            return Project.objects.all()
        return Project.objects.filter(Q(owner=user) | Q(members=user)).distinct()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
