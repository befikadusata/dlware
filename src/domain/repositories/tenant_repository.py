from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities import Tenant, TenantChain

class TenantRepository(ABC):
    @abstractmethod
    async def get_by_id(self, tenant_id: str) -> Optional[Tenant]:
        pass

    @abstractmethod
    async def get_by_tin(self, tin: str) -> Optional[Tenant]:
        pass

    @abstractmethod
    async def save(self, tenant: Tenant) -> None:
        pass

    @abstractmethod
    async def list_active(self) -> List[Tenant]:
        pass

    @abstractmethod
    async def get_chain(self, tenant_id: str) -> Optional[TenantChain]:
        pass

    @abstractmethod
    async def save_chain(self, chain: TenantChain) -> None:
        pass
