import logging

from fastapi import APIRouter, Depends, HTTPException

from ..security import verify_internal_api_key
from ..services.ner import extract_entities
from ..schemas import EntitiesRequest, EntitiesResponse

router = APIRouter(prefix="/api/v1", tags=["entities"])
logger = logging.getLogger(__name__)


@router.post("/entities", response_model=EntitiesResponse, dependencies=[Depends(verify_internal_api_key)])
async def entities(payload: EntitiesRequest):
    try:
        result = extract_entities(payload.text)
        return EntitiesResponse(entities=result)
    except Exception as exc:
        logger.exception("Entity extraction failed for document %s", payload.document_id)
        raise HTTPException(status_code=500, detail=f"Entity extraction failed: {exc}")
