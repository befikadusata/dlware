from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert
from src.domain.entities import IdempotencyCache
from src.domain.repositories.idempotency_repository import IdempotencyRepository
from datetime import datetime, timedelta

class SqlAlchemyIdempotencyRepository(IdempotencyRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_response(self, key: str, tenant_id: str) -> Optional[dict]:
        result = await self.session.execute(
            select(IdempotencyCache).where(
                IdempotencyCache.key == key,
                IdempotencyCache.tenant_id == tenant_id,
                IdempotencyCache.expires_at > datetime.utcnow()
            )
        )
        cached = result.scalar_one_or_none()
        return cached.response if cached else None

    async def save_response(self, key: str, tenant_id: str, response: dict) -> None:
        await self.session.execute(
            insert(IdempotencyCache).values(
                key=key,
                tenant_id=tenant_id,
                response=response,
                expires_at=datetime.utcnow() + timedelta(hours=24)
            )
        )
        await self.session.flush()
