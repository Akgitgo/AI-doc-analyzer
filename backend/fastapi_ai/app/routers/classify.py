import logging

from fastapi import APIRouter, Depends, HTTPException

from ..security import verify_internal_api_key
from ..services.classification import classify_document
from ..schemas import ClassifyRequest, ClassifyResponse

router = APIRouter(prefix="/api/v1", tags=["classification"])
logger = logging.getLogger(__name__)


@router.post("/classify", response_model=ClassifyResponse, dependencies=[Depends(verify_internal_api_key)])
async def classify(payload: ClassifyRequest):
    try:
        result = classify_document(payload.text)
        return ClassifyResponse(**result)
    except Exception as exc:
        logger.exception("Classification failed for document %s", payload.document_id)
        raise HTTPException(status_code=500, detail=f"Classification failed: {exc}")
