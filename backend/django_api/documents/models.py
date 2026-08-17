import uuid

from django.conf import settings
from django.db import models

from projects.models import Project


class DocumentStatus(models.TextChoices):
    UPLOADED = "uploaded", "Uploaded"
    SCANNING = "scanning", "Virus scanning"
    QUEUED = "queued", "Queued for processing"
    EXTRACTING = "extracting", "Extracting text (OCR)"
    CHUNKING = "chunking", "Chunking"
    EMBEDDING = "embedding", "Embedding"
    CLASSIFYING = "classifying", "Classifying"
    EXTRACTING_ENTITIES = "extracting_entities", "Extracting entities"
    SUMMARIZING = "summarizing", "Summarizing"
    READY = "ready", "Ready"
    FAILED = "failed", "Failed"


def document_upload_path(instance, filename):
    return f"projects/{instance.project_id}/documents/{instance.id}/{filename}"


class Document(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="documents")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="uploads"
    )
    file = models.FileField(upload_to=document_upload_path)
    original_filename = models.CharField(max_length=500)
    mime_type = models.CharField(max_length=100, blank=True, default="")
    size_bytes = models.BigIntegerField(default=0)
    status = models.CharField(
        max_length=30, choices=DocumentStatus.choices, default=DocumentStatus.UPLOADED
    )
    status_message = models.TextField(blank=True, default="")
    classification_label = models.CharField(max_length=100, blank=True, default="")
    classification_confidence = models.FloatField(null=True, blank=True)
    page_count = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["project", "status"]),
            models.Index(fields=["uploaded_by"]),
        ]

    def __str__(self):
        return self.original_filename


class ExtractedText(models.Model):
    document = models.OneToOneField(
        Document, on_delete=models.CASCADE, related_name="extracted_text"
    )
    raw_text = models.TextField(blank=True, default="")
    ocr_engine = models.CharField(max_length=50, blank=True, default="")
    ocr_confidence = models.FloatField(null=True, blank=True)
    summary = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Text for {self.document.original_filename}"


class Entity(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="entities")
    label = models.CharField(max_length=100)  # e.g. PERSON, ORG, DATE, MONEY
    text = models.CharField(max_length=1000)
    confidence = models.FloatField(null=True, blank=True)
    start_offset = models.IntegerField(null=True, blank=True)
    end_offset = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["document", "label"])]

    def __str__(self):
        return f"{self.label}: {self.text[:50]}"


class EmbeddingChunk(models.Model):
    """Metadata row mirroring each vector stored in ChromaDB (source of truth for vectors)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="chunks")
    chunk_index = models.IntegerField()
    text = models.TextField()
    token_count = models.IntegerField(default=0)
    vector_id = models.CharField(max_length=100)  # id of the vector inside ChromaDB
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["chunk_index"]
        indexes = [models.Index(fields=["document", "chunk_index"])]


class ChatSession(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="chat_sessions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=255, blank=True, default="New chat")
    created_at = models.DateTimeField(auto_now_add=True)


class ChatMessage(models.Model):
    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"

    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=20, choices=Role.choices)
    content = models.TextField()
    source_documents = models.JSONField(default=list, blank=True)  # citation metadata
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
