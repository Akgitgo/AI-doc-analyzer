"""Thin client for the internal FastAPI AI microservice.

Keeps all inter-service HTTP calls (auth header, base URL, timeouts,
retries) in one place so Celery tasks and views stay simple.
"""
import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    pass


class AIServiceClient:
    def __init__(self):
        self.base_url = settings.FASTAPI_AI_URL.rstrip("/")
        self.headers = {"X-Internal-Api-Key": settings.AI_SERVICE_API_KEY}

    def _post(self, path, json=None, files=None, timeout=120):
        url = f"{self.base_url}{path}"
        try:
            resp = requests.post(
                url, json=json, files=files, headers=self.headers, timeout=timeout
            )
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as exc:
            logger.exception("AI service call failed: %s", url)
            raise AIServiceError(str(exc)) from exc

    def extract_text(self, file_path, mime_type):
        with open(file_path, "rb") as f:
            files = {"file": (file_path.split("/")[-1], f, mime_type)}
            return self._post("/api/v1/extract", files=files)

    def chunk_and_embed(self, document_id, project_id, text):
        return self._post(
            "/api/v1/embed",
            json={"document_id": str(document_id), "project_id": str(project_id), "text": text},
        )

    def classify(self, document_id, text):
        return self._post(
            "/api/v1/classify",
            json={"document_id": str(document_id), "text": text},
        )

    def extract_entities(self, document_id, text):
        return self._post(
            "/api/v1/entities",
            json={"document_id": str(document_id), "text": text},
        )

    def summarize(self, document_id, text):
        return self._post(
            "/api/v1/summarize",
            json={"document_id": str(document_id), "text": text},
        )

    def chat(self, project_id, query, top_k=5):
        return self._post(
            "/api/v1/chat",
            json={"project_id": str(project_id), "query": query, "top_k": top_k},
        )

    def search(self, project_id, query, top_k=10):
        return self._post(
            "/api/v1/search",
            json={"project_id": str(project_id), "query": query, "top_k": top_k},
        )


ai_client = AIServiceClient()
