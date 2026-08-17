import logging
from functools import lru_cache

from transformers import pipeline

from ..config import settings

logger = logging.getLogger(__name__)

# Smaller distilled NLI model - good latency/accuracy tradeoff for zero-shot classification
# vs. the full facebook/bart-large-mnli. Swap via env var CLASSIFIER_MODEL if needed.
ZERO_SHOT_MODEL = "valhalla/distilbart-mnli-12-3"


@lru_cache(maxsize=1)
def get_classifier():
    logger.info("Loading zero-shot classification model: %s", ZERO_SHOT_MODEL)
    return pipeline("zero-shot-classification", model=ZERO_SHOT_MODEL)


def classify_document(text: str) -> dict:
    if not text.strip():
        return {"label": "other", "confidence": 0.0, "scores": {}}

    # Zero-shot models degrade on very long input; the first ~2000 chars carry
    # the strongest document-type signal (title, header, letterhead, structure).
    excerpt = text[:2000]

    classifier = get_classifier()
    result = classifier(excerpt, candidate_labels=settings.classification_labels, multi_label=False)
    scores = dict(zip(result["labels"], result["scores"]))
    top_label = result["labels"][0]
    top_score = result["scores"][0]
    return {"label": top_label, "confidence": round(top_score, 4), "scores": scores}
