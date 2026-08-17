import logging

from fastapi import APIRouter, Depends, HTTPException

from ..security import verify_internal_api_key
from ..services.summarization import summarize_text
from ..schemas import SummarizeRequest, SummarizeResponse

router = APIRouter(prefix="/api/v1", tags=["summarization"])
logger = logging.getLogger(__name__)


@router.post("/summarize", response_model=SummarizeResponse, dependencies=[Depends(verify_internal_api_key)])
async def summarize(payload: SummarizeRequest):
    try:
        summary = summarize_text(payload.text)
        return SummarizeResponse(summary=summary)
    except Exception as exc:
        logger.exception("Summarization failed for document %s", payload.document_id)
        raise HTTPException(status_code=500, detail=f"Summarization failed: {exc}")
