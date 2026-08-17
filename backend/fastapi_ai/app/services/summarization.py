import logging
from functools import lru_cache

import requests
from transformers import pipeline

from ..config import settings

logger = logging.getLogger(__name__)

MAX_INPUT_CHARS = 4000  # keep local summarizer input within its model's context window


@lru_cache(maxsize=1)
def get_summarizer():
    logger.info("Loading summarization model: %s", settings.summarization_model_name)
    return pipeline("summarization", model=settings.summarization_model_name)


def _summarize_locally(text: str) -> str:
    excerpt = text[:MAX_INPUT_CHARS]
    if len(excerpt.split()) < 40:
        return excerpt  # too short to meaningfully summarize
    summarizer = get_summarizer()
    result = summarizer(excerpt, max_length=180, min_length=40, do_sample=False)
    return result[0]["summary_text"].strip()


def _summarize_with_openai(text: str) -> str:
    """Optional higher-quality path if OPENAI_API_KEY is configured; falls back to local model."""
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            json={
                "model": settings.openai_model,
                "messages": [
                    {
                        "role": "system",
                        "content": "Summarize the enterprise document in 3-5 concise sentences.",
                    },
                    {"role": "user", "content": text[:12000]},
                ],
                "temperature": 0.2,
            },
            timeout=60,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        logger.exception("OpenAI summarization failed, falling back to local model")
        return _summarize_locally(text)


def summarize_text(text: str) -> str:
    if not text.strip():
        return ""
    if settings.openai_api_key:
        return _summarize_with_openai(text)
    return _summarize_locally(text)
