import mimetypes

from django.shortcuts import get_object_or_404
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from common.ai_client import AIServiceError, ai_client
from common.permissions import IsOwnerOrManager
from projects.models import Project
from .models import ChatMessage, ChatSession, Document, DocumentStatus
from .serializers import (
    ChatQuerySerializer,
    ChatSessionSerializer,
    DocumentDetailSerializer,
    DocumentSerializer,
    SearchQuerySerializer,
)
from .tasks import run_document_pipeline


class DocumentViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrManager]
    filterset_fields = ["project", "status", "classification_label"]
    search_fields = ["original_filename"]

    def get_queryset(self):
        user = self.request.user
        qs = Document.objects.select_related("project", "uploaded_by")
        if user.is_manager_or_above:
            return qs
        return qs.filter(project__owner=user) | qs.filter(project__members=user)

    def get_serializer_class(self):
        if self.action == "retrieve":
            return DocumentDetailSerializer
        return DocumentSerializer

    def perform_create(self, serializer):
        file_obj = self.request.data.get("file")
        mime_type = mimetypes.guess_type(file_obj.name)[0] or "application/octet-stream"
        document = serializer.save(
            uploaded_by=self.request.user,
            original_filename=file_obj.name,
            mime_type=mime_type,
            size_bytes=file_obj.size,
            status=DocumentStatus.UPLOADED,
        )
        # kick off the async processing pipeline (virus scan -> OCR -> ... -> ready)
        run_document_pipeline.delay(str(document.id))

    @action(detail=True, methods=["post"])
    def reprocess(self, request, pk=None):
        document = self.get_object()
        document.status = DocumentStatus.QUEUED
        document.status_message = ""
        document.save(update_fields=["status", "status_message"])
        run_document_pipeline.delay(str(document.id))
        return Response({"detail": "Reprocessing queued."}, status=status.HTTP_202_ACCEPTED)


class ProjectSearchView(APIView):
    """Semantic search across a project's documents (delegates to the AI service / ChromaDB)."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, project_id):
        project = get_object_or_404(Project, id=project_id)
        serializer = SearchQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            result = ai_client.search(
                project.id, serializer.validated_data["query"], serializer.validated_data["top_k"]
            )
        except AIServiceError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)
        return Response(result)


class ChatSessionViewSet(viewsets.ModelViewSet):
    serializer_class = ChatSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ChatSession.objects.filter(user=self.request.user).prefetch_related("messages")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=["post"])
    def message(self, request, pk=None):
        """RAG chat turn: persist the user message, call the AI service, persist the reply."""
        session = self.get_object()
        serializer = ChatQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        query = serializer.validated_data["query"]
        top_k = serializer.validated_data["top_k"]

        ChatMessage.objects.create(session=session, role=ChatMessage.Role.USER, content=query)

        try:
            result = ai_client.chat(session.project_id, query, top_k)
        except AIServiceError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

        assistant_message = ChatMessage.objects.create(
            session=session,
            role=ChatMessage.Role.ASSISTANT,
            content=result.get("answer", ""),
            source_documents=result.get("sources", []),
        )
        return Response(
            {
                "answer": assistant_message.content,
                "sources": assistant_message.source_documents,
                "session": str(session.id),
            }
        )
