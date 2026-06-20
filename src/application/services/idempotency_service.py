import logging
from src.domain.repositories.idempotency_repository import IdempotencyRepository

logger = logging.getLogger(__name__)

class IdempotencyService:
    def __init__(self, repo: IdempotencyRepository):
        self.repo = repo

    async def check(self, key: str, tenant_id: str) -> dict | None:
        cached = await self.repo.get_response(key, tenant_id)
        if cached:
            logger.info(f"Idempotency cache hit for key {key}")
        return cached

    async def save(self, key: str, tenant_id: str, response: dict):
        await self.repo.save_response(key, tenant_id, response)
        logger.info(f"Idempotency key saved: {key}")
