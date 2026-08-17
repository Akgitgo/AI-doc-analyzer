import logging

from fastapi import APIRouter, Depends, HTTPException

from ..security import verify_internal_api_key
from ..services.rag import retrieve
from ..schemas import SearchRequest, SearchResponse

router = APIRouter(prefix="/api/v1", tags=["search"])
logger = logging.getLogger(__name__)


@router.post("/search", response_model=SearchResponse, dependencies=[Depends(verify_internal_api_key)])
async def search(payload: SearchRequest):
    try:
        hits = retrieve(payload.project_id, payload.query, payload.top_k)
        return SearchResponse(results=hits)
    except Exception as exc:
        logger.exception("Search failed for project %s", payload.project_id)
        raise HTTPException(status_code=500, detail=f"Search failed: {exc}")
