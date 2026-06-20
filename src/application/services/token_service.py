import httpx
import logging
from datetime import datetime, timedelta
from src.config import settings
from src.domain.repositories.tenant_repository import TenantRepository
from src.domain.entities import Tenant

logger = logging.getLogger(__name__)

class TokenService:
    def __init__(self, tenant_repo: TenantRepository):
        self.base_url = settings.EIMS_API_BASE_URL
        self.tenant_repo = tenant_repo
        self._cache = {}

    async def get_valid_token(self, tenant_id: str) -> str:
        cache_key = f"eims_token:{tenant_id}"
        if cache_key in self._cache:
            token, expiry = self._cache[cache_key]
            if expiry > datetime.utcnow():
                return token

        tenant = await self.tenant_repo.get_by_id(tenant_id)
        if not tenant:
            raise ValueError(f"Tenant {tenant_id} not found")

        token, expires_at = await self._refresh_token(tenant)
        self._cache[cache_key] = (token, expires_at)
        return token

    async def _refresh_token(self, tenant: Tenant) -> tuple[str, datetime]:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/auth/token",
                json={
                    "clientId": tenant.eims_client_id,
                    "clientSecret": tenant.eims_client_secret,
                    "apiKey": tenant.eims_api_key
                }
            )
            response.raise_for_status()
            data = response.json()
            token = data["accessToken"]
            expires_in = data.get("expiresIn", 3600)
            expires_at = datetime.utcnow() + timedelta(seconds=expires_in - 60)
            return token, expires_at
