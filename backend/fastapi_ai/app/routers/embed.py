import logging

from fastapi import APIRouter, Depends, HTTPException

from ..security import verify_internal_api_key
from ..services.chunking import chunk_text
from ..services.embeddings import embed_texts
from ..services import vectorstore
from ..schemas import EmbedRequest, EmbedResponse

router = APIRouter(prefix="/api/v1", tags=["embedding"])
logger = logging.getLogger(__name__)


@router.post("/embed", response_model=EmbedResponse, dependencies=[Depends(verify_internal_api_key)])
async def embed(payload: EmbedRequest):
    try:
        # re-indexing an updated document should replace, not duplicate, its vectors
        vectorstore.delete_document_chunks(payload.document_id)

        chunks = chunk_text(payload.text)
        if not chunks:
            return EmbedResponse(document_id=payload.document_id, chunk_count=0, vector_ids=[])

        embeddings = embed_texts(chunks)
        vector_ids = vectorstore.upsert_chunks(
            payload.document_id, payload.project_id, chunks, embeddings
        )
        return EmbedResponse(
            document_id=payload.document_id, chunk_count=len(chunks), vector_ids=vector_ids
        )
    except Exception as exc:
        logger.exception("Embedding failed for document %s", payload.document_id)
        raise HTTPException(status_code=500, detail=f"Embedding failed: {exc}")
