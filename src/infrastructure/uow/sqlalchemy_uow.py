from src.application.uow.base import UnitOfWork
from src.infrastructure.repositories.sqlalchemy_invoice_repository import SqlAlchemyInvoiceRepository
from src.infrastructure.repositories.sqlalchemy_tenant_repository import SqlAlchemyTenantRepository
from sqlalchemy.ext.asyncio import AsyncSession
from src.infrastructure.database import async_session

class SqlAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session_factory=async_session):
        self.session_factory = session_factory

    async def __aenter__(self):
        self.session = self.session_factory()
        self.invoices = SqlAlchemyInvoiceRepository(self.session)
        self.tenants = SqlAlchemyTenantRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.rollback()
        await self.session.close()

    async def commit(self):
        # Dispatch events collected from entities before committing
        # In a full implementation, we'd iterate over all repositories/session and collect events
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()
