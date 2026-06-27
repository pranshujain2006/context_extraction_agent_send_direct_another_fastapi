from typing import Any, Dict, Optional

import httpx
from fastapi import HTTPException, status

from app.core.config import settings


class ForwardService:
    """
    Extracted raw Mongo JSON ko target API par direct POST karta hai.
    Target API ke request body me wahi JSON jata hai jo Mongo se extracted hai.
    """

    async def forward_to_api(
        self,
        payload: Any,
        target_api_url: Optional[str] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        url = target_api_url or settings.default_target_api_url
        request_headers = headers or {}

        try:
            async with httpx.AsyncClient(timeout=settings.api_timeout_seconds) as client:
                response = await client.post(
                    url,
                    json=payload,
                    headers=request_headers,
                )
        except httpx.RequestError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Target API request failed: {str(exc)}",
            ) from exc

        try:
            downstream_response: Any = response.json()
        except ValueError:
            downstream_response = response.text

        if response.status_code >= 400:
            return {
                "status": "failed",
                "message": "Mongo data forwarded, but target API returned an error.",
                "forwarded_to": url,
                "downstream_status_code": response.status_code,
                "forwarded_payload": payload,
                "downstream_response": downstream_response,
            }

        return {
            "status": "success",
            "message": "Mongo data forwarded to target API successfully.",
            "forwarded_to": url,
            "downstream_status_code": response.status_code,
            "forwarded_payload": payload,
            "downstream_response": downstream_response,
        }
