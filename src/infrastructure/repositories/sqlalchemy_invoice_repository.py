from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from src.domain.entities import Invoice, Outbox
from src.domain.repositories.invoice_repository import InvoiceRepository
from datetime import datetime, timedelta

class SqlAlchemyInvoiceRepository(InvoiceRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, invoice_id: str) -> Optional[Invoice]:
        result = await self.session.execute(select(Invoice).where(Invoice.id == invoice_id))
        return result.scalar_one_or_none()

    async def save(self, invoice: Invoice) -> None:
        self.session.add(invoice)
        await self.session.flush()

    async def list_by_tenant(self, tenant_id: str, status: Optional[str] = None, page: int = 1, limit: int = 50) -> List[Invoice]:
        query = select(Invoice).where(Invoice.tenant_id == tenant_id)
        if status:
            query = query.where(Invoice.status == status)
        query = query.order_by(Invoice.created_at.desc()).limit(limit).offset((page - 1) * limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def count_by_tenant(self, tenant_id: str) -> int:
        query = select(func.count()).select_from(Invoice).where(Invoice.tenant_id == tenant_id)
        result = await self.session.execute(query)
        return result.scalar() or 0

    async def get_by_irn(self, tenant_id: str, irn: str) -> Optional[Invoice]:
        query = select(Invoice).where(Invoice.tenant_id == tenant_id, Invoice.irn == irn)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def get_by_doc_number(self, tenant_id: str, doc_number: int) -> Optional[Invoice]:
        query = select(Invoice).where(Invoice.tenant_id == tenant_id, Invoice.doc_number == doc_number)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def add_to_outbox(self, outbox: Outbox) -> None:
        self.session.add(outbox)
        await self.session.flush()

    async def get_outbox_by_invoice_id(self, invoice_id: str) -> Optional[Outbox]:
        result = await self.session.execute(select(Outbox).where(Outbox.invoice_id == invoice_id))
        return result.scalar_one_or_none()

    async def get_pending_outbox(self, limit: int = 50) -> List[Outbox]:
        query = select(Outbox).where(Outbox.completed_at == None).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_pending_older_than(self, minutes: int, limit: int = 50) -> List[Invoice]:
        threshold = datetime.utcnow() - timedelta(minutes=minutes)
        query = select(Invoice).where(
            Invoice.status == "PENDING",
            Invoice.created_at <= threshold
        ).limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_queued(self, limit: int = 50) -> List[Invoice]:
        query = select(Invoice).where(Invoice.status == "QUEUED").limit(limit)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def update_status(self, invoice_id: str, status: str, irn: Optional[str] = None, registered_at: Optional[datetime] = None) -> None:
        values = {"status": status}
        if irn:
            values["irn"] = irn
        if registered_at:
            values["registered_at"] = registered_at
            
        await self.session.execute(
            update(Invoice).where(Invoice.id == invoice_id).values(**values)
        )
        await self.session.flush()
