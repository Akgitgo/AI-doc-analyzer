import logging
import uuid
from functools import lru_cache

import chromadb

from ..config import settings

logger = logging.getLogger(__name__)

COLLECTION_NAME = "document_chunks"


@lru_cache(maxsize=1)
def get_client() -> chromadb.HttpClient:
    return chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)


def get_collection():
    client = get_client()
    return client.get_or_create_collection(
        name=COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )


def upsert_chunks(document_id: str, project_id: str, chunks: list[str], embeddings: list[list[float]]) -> list[str]:
    collection = get_collection()
    ids = [f"{document_id}:{uuid.uuid4().hex[:8]}" for _ in chunks]
    metadatas = [
        {"document_id": document_id, "project_id": project_id, "chunk_index": i}
        for i in range(len(chunks))
    ]
    collection.upsert(ids=ids, embeddings=embeddings, documents=chunks, metadatas=metadatas)
    return ids


def query(project_id: str, query_embedding: list[float], top_k: int = 5) -> list[dict]:
    collection = get_collection()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where={"project_id": project_id},
    )
    hits = []
    for doc, meta, distance in zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    ):
        hits.append(
            {
                "document_id": meta["document_id"],
                "chunk_text": doc,
                "score": 1 - distance,  # cosine distance -> similarity
            }
        )
    return hits


def delete_document_chunks(document_id: str):
    collection = get_collection()
    collection.delete(where={"document_id": document_id})
