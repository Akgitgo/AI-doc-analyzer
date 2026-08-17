import os

from django.conf import settings
from rest_framework import serializers

from .models import ChatMessage, ChatSession, Document, Entity, ExtractedText


class EntitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Entity
        fields = ("id", "label", "text", "confidence", "start_offset", "end_offset")


class ExtractedTextSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExtractedText
        fields = ("raw_text", "ocr_engine", "ocr_confidence", "summary")


class DocumentSerializer(serializers.ModelSerializer):
    uploaded_by_username = serializers.ReadOnlyField(source="uploaded_by.username")

    class Meta:
        model = Document
        fields = (
            "id", "project", "uploaded_by", "uploaded_by_username", "file",
            "original_filename", "mime_type", "size_bytes", "status", "status_message",
            "classification_label", "classification_confidence", "page_count",
            "created_at", "updated_at", "processed_at",
        )
        read_only_fields = (
            "id", "uploaded_by", "status", "status_message", "classification_label",
            "classification_confidence", "page_count", "created_at", "updated_at",
            "processed_at", "mime_type", "size_bytes", "original_filename",
        )

    def validate_file(self, value):
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        if value.size > max_bytes:
            raise serializers.ValidationError(
                f"File exceeds max upload size of {settings.MAX_UPLOAD_SIZE_MB}MB."
            )
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in settings.ALLOWED_UPLOAD_EXTENSIONS:
            raise serializers.ValidationError(f"File type {ext} not allowed.")
        return value


class DocumentDetailSerializer(DocumentSerializer):
    extracted_text = ExtractedTextSerializer(read_only=True)
    entities = EntitySerializer(many=True, read_only=True)

    class Meta(DocumentSerializer.Meta):
        fields = DocumentSerializer.Meta.fields + ("extracted_text", "entities")


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ("id", "role", "content", "source_documents", "created_at")
        read_only_fields = fields


class ChatSessionSerializer(serializers.ModelSerializer):
    messages = ChatMessageSerializer(many=True, read_only=True)

    class Meta:
        model = ChatSession
        fields = ("id", "project", "user", "title", "messages", "created_at")
        read_only_fields = ("id", "user", "created_at", "messages")


class ChatQuerySerializer(serializers.Serializer):
    session = serializers.UUIDField(required=False)
    query = serializers.CharField()
    top_k = serializers.IntegerField(default=5, min_value=1, max_value=20)


class SearchQuerySerializer(serializers.Serializer):
    query = serializers.CharField()
    top_k = serializers.IntegerField(default=10, min_value=1, max_value=50)
