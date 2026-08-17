import logging
from functools import lru_cache

import spacy

from ..config import settings

logger = logging.getLogger(__name__)

# Entities most useful for enterprise documents (invoices, contracts, filings)
RELEVANT_LABELS = {"PERSON", "ORG", "GPE", "DATE", "MONEY", "LAW", "PERCENT", "CARDINAL", "NORP"}


@lru_cache(maxsize=1)
def get_nlp():
    logger.info("Loading spaCy model: %s", settings.ner_model_name)
    return spacy.load(settings.ner_model_name)


def extract_entities(text: str) -> list[dict]:
    if not text.strip():
        return []

    nlp = get_nlp()
    # spaCy's default max_length can be exceeded by long scanned documents
    nlp.max_length = max(nlp.max_length, len(text) + 1000)
    doc = nlp(text[:1_000_000])  # safety cap for pathological inputs

    entities = []
    for ent in doc.ents:
        if ent.label_ in RELEVANT_LABELS:
            entities.append(
                {
                    "label": ent.label_,
                    "text": ent.text,
                    "start": ent.start_char,
                    "end": ent.end_char,
                    "confidence": None,  # spaCy's default NER doesn't expose per-entity scores
                }
            )
    return entities
