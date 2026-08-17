from django.db.models import Avg, Count, F
from django.db.models.functions import TruncDay
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from documents.models import Document, DocumentStatus
from projects.models import Project


class OverviewAnalyticsView(APIView):
    """Org-wide (or user-scoped) KPIs: volumes, status breakdown, classification mix."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        documents = Document.objects.all() if user.is_manager_or_above else Document.objects.filter(
            project__owner=user
        )
        projects = Project.objects.all() if user.is_manager_or_above else Project.objects.filter(
            owner=user
        )

        status_breakdown = documents.values("status").annotate(count=Count("id"))
        classification_breakdown = (
            documents.exclude(classification_label="")
            .values("classification_label")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )
        daily_uploads = (
            documents.annotate(day=TruncDay("created_at"))
            .values("day")
            .annotate(count=Count("id"))
            .order_by("day")
        )
        avg_processing_seconds = documents.filter(
            status=DocumentStatus.READY, processed_at__isnull=False
        ).annotate(
            processing_time=F("processed_at") - F("created_at")
        ).aggregate(avg=Avg("processing_time"))["avg"]

        return Response(
            {
                "total_projects": projects.count(),
                "total_documents": documents.count(),
                "status_breakdown": list(status_breakdown),
                "classification_breakdown": list(classification_breakdown),
                "daily_uploads": list(daily_uploads),
                "avg_processing_time_seconds": (
                    avg_processing_seconds.total_seconds() if avg_processing_seconds else None
                ),
            }
        )
