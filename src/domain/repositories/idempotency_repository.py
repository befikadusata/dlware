from abc import ABC, abstractmethod
from typing import Optional

class IdempotencyRepository(ABC):
    @abstractmethod
    async def get_response(self, key: str, tenant_id: str) -> Optional[dict]:
        pass

    @abstractmethod
    async def save_response(self, key: str, tenant_id: str, response: dict) -> None:
        pass
