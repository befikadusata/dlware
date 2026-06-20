from typing import Dict, Any
from src.domain.entities import Invoice, Outbox
from src.application.uow.base import UnitOfWork
from src.domain.events.invoice_events import InvoiceCreated
from src.infrastructure.lock_service import lock_service
import uuid

class RegisterInvoiceUseCase:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def execute(
        self,
        tenant_id: str,
        idempotency_key: str,
        invoice_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        
        async def _process():
            async with self.uow:
                tenant = await self.uow.tenants.get_by_id(tenant_id)
                if not tenant:
                    raise ValueError("Tenant not found")
                
                chain = await self.uow.tenants.get_chain(tenant_id)
                if not chain:
                    from src.domain.entities import TenantChain
                    chain = TenantChain(tenant_id=tenant.id, doc_number=0)
                    await self.uow.tenants.save_chain(chain)

                doc_number = chain.increment_sequence()
                
                new_invoice = Invoice(
                    tenant_id=tenant.id,
                    idempotency_key=idempotency_key,
                    doc_number=doc_number,
                    status="PENDING"
                )
                
                # Record Domain Event instead of manual Outbox creation
                new_invoice.record_event(InvoiceCreated(invoice_id=str(new_invoice.id), payload=invoice_data))
                
                await self.uow.invoices.save(new_invoice)
                await self.uow.commit()

                return {
                    "id": str(new_invoice.id),
                    "docNumber": new_invoice.doc_number,
                    "status": new_invoice.status
                }

        return await lock_service.with_lock(tenant_id, _process)
