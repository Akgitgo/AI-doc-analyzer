import logging
from functools import lru_cache

import requests
from transformers import pipeline

from ..config import settings
from . import vectorstore
from .embeddings import embed_texts

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_qa_pipeline():
    logger.info("Loading local extractive QA model: distilbert-base-cased-distilled-squad")
    return pipeline("question-answering", model="distilbert-base-cased-distilled-squad")


def retrieve(project_id: str, query_text: str, top_k: int) -> list[dict]:
    query_embedding = embed_texts([query_text])[0]
    return vectorstore.query(project_id, query_embedding, top_k)


def _answer_with_openai(query_text: str, context: str) -> str:
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            json={
                "model": settings.openai_model,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Answer the user's question using ONLY the provided document "
                            "excerpts. If the answer isn't in the excerpts, say so clearly."
                        ),
                    },
                    {"role": "user", "content": f"Excerpts:\n{context}\n\nQuestion: {query_text}"},
                ],
                "temperature": 0.1,
            },
            timeout=60,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        logger.exception("OpenAI chat completion failed, falling back to local QA model")
        return _answer_locally(query_text, context)


def _answer_locally(query_text: str, context: str) -> str:
    if not context.strip():
        return "I couldn't find anything relevant in this project's documents."
    qa = get_qa_pipeline()
    # distilbert-QA has a ~512 token window; keep context within that budget
    result = qa(question=query_text, context=context[:3000])
    answer = result.get("answer", "").strip()
    if not answer or result.get("score", 0) < 0.05:
        return "I found some related passages, but couldn't confidently extract a direct answer. See sources below."
    return answer


def answer_query(project_id: str, query_text: str, top_k: int = 5) -> dict:
    hits = retrieve(project_id, query_text, top_k)
    if not hits:
        return {
            "answer": "No indexed documents found for this project yet.",
            "sources": [],
        }

    context = "\n\n---\n\n".join(h["chunk_text"] for h in hits)

    if settings.openai_api_key:
        answer = _answer_with_openai(query_text, context)
    else:
        answer = _answer_locally(query_text, context)

    return {
        "answer": answer,
        "sources": [
            {"document_id": h["document_id"], "chunk_text": h["chunk_text"][:300], "score": h["score"]}
            for h in hits
        ],
    }
