from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from src.domain.entities import Tenant, TenantChain
from src.domain.repositories.tenant_repository import TenantRepository

class SqlAlchemyTenantRepository(TenantRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, tenant_id: str) -> Optional[Tenant]:
        result = await self.session.execute(select(Tenant).where(Tenant.id == tenant_id))
        return result.scalar_one_or_none()

    async def get_by_tin(self, tin: str) -> Optional[Tenant]:
        result = await self.session.execute(select(Tenant).where(Tenant.tin == tin))
        return result.scalar_one_or_none()

    async def save(self, tenant: Tenant) -> None:
        self.session.add(tenant)
        await self.session.flush()

    async def list_active(self) -> List[Tenant]:
        result = await self.session.execute(select(Tenant).where(Tenant.active == True))
        return list(result.scalars().all())

    async def get_chain(self, tenant_id: str) -> Optional[TenantChain]:
        result = await self.session.execute(select(TenantChain).where(TenantChain.tenant_id == tenant_id))
        return result.scalar_one_or_none()

    async def save_chain(self, chain: TenantChain) -> None:
        self.session.add(chain)
        await self.session.flush()
