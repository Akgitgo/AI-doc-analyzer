import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from ..security import verify_internal_api_key
from ..services.ocr import extract_text
from ..schemas import ExtractResponse

router = APIRouter(prefix="/api/v1", tags=["extraction"])
logger = logging.getLogger(__name__)


@router.post("/extract", response_model=ExtractResponse, dependencies=[Depends(verify_internal_api_key)])
async def extract(file: UploadFile = File(...)):
    try:
        file_bytes = await file.read()
        result = extract_text(file_bytes, file.content_type or "", file.filename or "")
        return ExtractResponse(**result)
    except Exception as exc:
        logger.exception("Extraction failed for %s", file.filename)
        raise HTTPException(status_code=422, detail=f"Failed to extract text: {exc}")
