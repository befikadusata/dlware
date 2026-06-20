import httpx
from typing import Optional, Dict, Any
from src.config import settings
import asyncio

class EIMSClient:
    def __init__(self):
        self.base_url = settings.EIMS_API_BASE_URL
        self.client_id = settings.EIMS_CLIENT_ID
        self.client_secret = settings.EIMS_CLIENT_SECRET
        self.api_key = settings.EIMS_API_KEY
        self._token: Optional[str] = None
        self._token_expiry: Optional[float] = None

    async def _get_token(self) -> str:
        if self._token and self._token_expiry and self._token_expiry > asyncio.get_event_loop().time() + 60:
            return self._token
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/auth/token",
                json={"clientId": self.client_id, "clientSecret": self.client_secret, "apiKey": self.api_key}
            )
            resp.raise_for_status()
            data = resp.json()
            self._token = data["accessToken"]
            self._token_expiry = asyncio.get_event_loop().time() + 3600
            return self._token

    async def register_invoice(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        token = await self._get_token()
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{self.base_url}/invoices/register",
                json=payload,
                headers={"Authorization": f"Bearer {token}"}
            )
            resp.raise_for_status()
            return resp.json()

    async def verify_invoice(self, doc_number: str) -> Dict[str, Any]:
        token = await self._get_token()
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/invoices/verify/{doc_number}",
                headers={"Authorization": f"Bearer {token}"}
            )
            resp.raise_for_status()
            return resp.json()
