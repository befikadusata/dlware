from abc import ABC, abstractmethod
from typing import List, Optional
from src.domain.entities import Invoice, Outbox
from datetime import datetime

class InvoiceRepository(ABC):
    @abstractmethod
    async def get_by_id(self, invoice_id: str) -> Optional[Invoice]:
        pass

    @abstractmethod
    async def save(self, invoice: Invoice) -> None:
        pass

    @abstractmethod
    async def list_by_tenant(self, tenant_id: str, status: Optional[str] = None, page: int = 1, limit: int = 50) -> List[Invoice]:
        pass

    @abstractmethod
    async def count_by_tenant(self, tenant_id: str) -> int:
        pass

    @abstractmethod
    async def get_by_irn(self, tenant_id: str, irn: str) -> Optional[Invoice]:
        pass

    @abstractmethod
    async def get_by_doc_number(self, tenant_id: str, doc_number: int) -> Optional[Invoice]:
        pass

    @abstractmethod
    async def add_to_outbox(self, outbox: Outbox) -> None:
        pass

    @abstractmethod
    async def get_outbox_by_invoice_id(self, invoice_id: str) -> Optional[Outbox]:
        pass

    @abstractmethod
    async def get_pending_outbox(self, limit: int = 50) -> List[Outbox]:
        pass

    @abstractmethod
    async def get_pending_older_than(self, minutes: int, limit: int = 50) -> List[Invoice]:
        pass

    @abstractmethod
    async def get_queued(self, limit: int = 50) -> List[Invoice]:
        pass

    @abstractmethod
    async def update_status(self, invoice_id: str, status: str, irn: Optional[str] = None, registered_at: Optional[datetime] = None) -> None:
        pass
