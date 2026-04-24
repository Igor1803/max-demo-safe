import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


async def send_message(chat_id: str, text: str) -> None:
    url = f"{settings.max_api_base_url.rstrip('/')}/messages"
    headers = {"Authorization": settings.max_bot_token}
    payload = {"chat_id": chat_id, "text": f"[DEMO ONLY] {text}"}
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(url, json=payload, headers=headers)
        if response.status_code >= 400:
            logger.error("MAX send failed: %s %s", response.status_code, response.text)
