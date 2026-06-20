from src.application.uow.base import UnitOfWork
from src.infrastructure.repositories.sqlalchemy_invoice_repository import SqlAlchemyInvoiceRepository
from src.infrastructure.repositories.sqlalchemy_tenant_repository import SqlAlchemyTenantRepository
from sqlalchemy.ext.asyncio import AsyncSession
from src.infrastructure.database import async_session
import structlog

logger = structlog.get_logger(__name__)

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
        # Collect events from all entities in the session
        events = []
        for obj in self.session.new.union(self.session.dirty):
            if hasattr(obj, 'collect_events'):
                events.extend(obj.collect_events())
        
        await self.session.commit()
        
        # Dispatch events
        for event in events:
            # Here we would call the event dispatcher
            # E.g., event_dispatcher.dispatch(event)
            logger.info(f"Dispatched event: {type(event).__name__}")

    async def rollback(self):
        await self.session.rollback()
