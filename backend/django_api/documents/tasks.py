import logging

from celery import chain, shared_task
from django.utils import timezone

from common.ai_client import AIServiceError, ai_client
from .models import (
    Document,
    DocumentStatus,
    Entity,
    ExtractedText,
)

logger = logging.getLogger(__name__)


def _set_status(document_id, status, message=""):
    Document.objects.filter(id=document_id).update(
        status=status, status_message=message, updated_at=timezone.now()
    )


@shared_task(bind=True, max_retries=3, default_retry_delay=15)
def virus_scan_document(self, document_id):
    """Placeholder AV scan hook. Swap in ClamAV / cloud AV scanning for production."""
    try:
        _set_status(document_id, DocumentStatus.SCANNING)
        # NOTE: integrate a real scanner (e.g. clamd) here before trusting uploads.
        _set_status(document_id, DocumentStatus.QUEUED)
        return document_id
    except Exception as exc:
        logger.exception("Virus scan failed for %s", document_id)
        self.retry(exc=exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=15)
def extract_text_task(self, document_id):
    try:
        document = Document.objects.get(id=document_id)
        _set_status(document_id, DocumentStatus.EXTRACTING)
        result = ai_client.extract_text(document.file.path, document.mime_type or "application/pdf")
        ExtractedText.objects.update_or_create(
            document=document,
            defaults={
                "raw_text": result.get("text", ""),
                "ocr_engine": result.get("engine", ""),
                "ocr_confidence": result.get("confidence"),
            },
        )
        Document.objects.filter(id=document_id).update(page_count=result.get("page_count"))
        return document_id
    except AIServiceError as exc:
        self.retry(exc=exc)
    except Exception:
        _set_status(document_id, DocumentStatus.FAILED, "Text extraction failed")
        raise


@shared_task(bind=True, max_retries=3, default_retry_delay=15)
def chunk_and_embed_task(self, document_id):
    try:
        document = Document.objects.get(id=document_id)
        text = document.extracted_text.raw_text
        _set_status(document_id, DocumentStatus.CHUNKING)
        # FastAPI chunks, embeds, and stores vectors in ChromaDB keyed by project + document
        ai_client.chunk_and_embed(document_id, document.project_id, text)
        _set_status(document_id, DocumentStatus.EMBEDDING)
        return document_id
    except AIServiceError as exc:
        self.retry(exc=exc)
    except Exception:
        _set_status(document_id, DocumentStatus.FAILED, "Embedding failed")
        raise


@shared_task(bind=True, max_retries=3, default_retry_delay=15)
def classify_document_task(self, document_id):
    try:
        document = Document.objects.get(id=document_id)
        _set_status(document_id, DocumentStatus.CLASSIFYING)
        text = document.extracted_text.raw_text
        result = ai_client.classify(document_id, text)
        Document.objects.filter(id=document_id).update(
            classification_label=result.get("label", ""),
            classification_confidence=result.get("confidence"),
        )
        return document_id
    except AIServiceError as exc:
        self.retry(exc=exc)
    except Exception:
        _set_status(document_id, DocumentStatus.FAILED, "Classification failed")
        raise


@shared_task(bind=True, max_retries=3, default_retry_delay=15)
def extract_entities_task(self, document_id):
    try:
        document = Document.objects.get(id=document_id)
        _set_status(document_id, DocumentStatus.EXTRACTING_ENTITIES)
        text = document.extracted_text.raw_text
        result = ai_client.extract_entities(document_id, text)
        Entity.objects.filter(document=document).delete()
        Entity.objects.bulk_create(
            [
                Entity(
                    document=document,
                    label=e["label"],
                    text=e["text"],
                    confidence=e.get("confidence"),
                    start_offset=e.get("start"),
                    end_offset=e.get("end"),
                )
                for e in result.get("entities", [])
            ]
        )
        return document_id
    except AIServiceError as exc:
        self.retry(exc=exc)
    except Exception:
        _set_status(document_id, DocumentStatus.FAILED, "Entity extraction failed")
        raise


@shared_task(bind=True, max_retries=3, default_retry_delay=15)
def summarize_document_task(self, document_id):
    try:
        document = Document.objects.get(id=document_id)
        _set_status(document_id, DocumentStatus.SUMMARIZING)
        text = document.extracted_text.raw_text
        result = ai_client.summarize(document_id, text)
        ExtractedText.objects.filter(document=document).update(summary=result.get("summary", ""))
        Document.objects.filter(id=document_id).update(
            status=DocumentStatus.READY, processed_at=timezone.now(), status_message=""
        )
        return document_id
    except AIServiceError as exc:
        self.retry(exc=exc)
    except Exception:
        _set_status(document_id, DocumentStatus.FAILED, "Summarization failed")
        raise


@shared_task
def run_document_pipeline(document_id):
    """Kick off the full async pipeline as a Celery chain (each step retries independently)."""
    workflow = chain(
        virus_scan_document.s(document_id),
        extract_text_task.s(),
        chunk_and_embed_task.s(),
        classify_document_task.s(),
        extract_entities_task.s(),
        summarize_document_task.s(),
    )
    workflow.apply_async()
