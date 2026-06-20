from abc import ABC, abstractmethod
from src.domain.repositories.invoice_repository import InvoiceRepository
from src.domain.repositories.tenant_repository import TenantRepository

class UnitOfWork(ABC):
    invoices: InvoiceRepository
    tenants: TenantRepository

    @abstractmethod
    async def __aenter__(self):
        pass

    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass

    @abstractmethod
    async def commit(self):
        pass

    @abstractmethod
    async def rollback(self):
        pass
