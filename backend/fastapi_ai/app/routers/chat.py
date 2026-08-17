import logging

from fastapi import APIRouter, Depends, HTTPException

from ..security import verify_internal_api_key
from ..services.rag import answer_query
from ..schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/api/v1", tags=["chat"])
logger = logging.getLogger(__name__)


@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(verify_internal_api_key)])
async def chat(payload: ChatRequest):
    try:
        result = answer_query(payload.project_id, payload.query, payload.top_k)
        return ChatResponse(**result)
    except Exception as exc:
        logger.exception("RAG chat failed for project %s", payload.project_id)
        raise HTTPException(status_code=500, detail=f"Chat failed: {exc}")
