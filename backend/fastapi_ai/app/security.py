from fastapi import Header, HTTPException, status

from .config import settings


async def verify_internal_api_key(x_internal_api_key: str = Header(...)):
    """Simple shared-secret auth between Django and the internal AI microservice.

    This service is never exposed directly to the internet - it sits behind the
    Django API on the internal Docker network. Swap for mTLS in a hardened deploy.
    """
    if x_internal_api_key != settings.internal_api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid service credentials")
