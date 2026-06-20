import asyncio
import structlog
from datetime import datetime, timedelta
from src.infrastructure.celery_app import celery_app
from src.infrastructure.database import async_session
from src.domain.entities import Outbox, Invoice, Tenant, TenantChain
from src.infrastructure.eims_client import EIMSClient
from src.infrastructure.lock_service import lock_service
from src.infrastructure.metrics import invoice_registered_total
from src.domain.services.payload_assembler import PayloadAssembler
from src.domain.value_objects.invoice_item import DomainInvoiceItem
from src.domain.value_objects.money import Money
from src.domain.value_objects.tax_rate import TaxRate, TaxCode
from src.application.services.signing_service import sign_payload
from src.infrastructure.repositories.sqlalchemy_invoice_repository import SqlAlchemyInvoiceRepository
from src.infrastructure.repositories.sqlalchemy_tenant_repository import SqlAlchemyTenantRepository

logger = structlog.get_logger(__name__)
client = EIMSClient()

async def _process_invoice_async(invoice_id: str):
    async with async_session() as db:
        invoice_repo = SqlAlchemyInvoiceRepository(db)
        tenant_repo = SqlAlchemyTenantRepository(db)
        
        # 1. Fetch Entities
        invoice = await invoice_repo.get_by_id(invoice_id)
        if not invoice:
            logger.error("Invoice not found", invoice_id=invoice_id)
            return
            
        if invoice.is_registered:
            logger.info("Invoice already registered", invoice_id=invoice_id)
            return

        tenant = await tenant_repo.get_by_id(str(invoice.tenant_id))
        chain = await tenant_repo.get_chain(str(invoice.tenant_id))
        
        # Fetch outbox entry
        outbox = await invoice_repo.get_outbox_by_invoice_id(str(invoice.id))
        
        if not tenant or not chain or not outbox:
            logger.error("Missing related entities for invoice processing", invoice_id=invoice_id)
            return

        tenant_id = str(invoice.tenant_id)

        async def _submit():
            try:
                # 2. Map Payload to Domain Objects
                items_data = outbox.payload.get("items", [])
                domain_items = []
                for item in items_data:
                    domain_items.append(DomainInvoiceItem(
                        item_code=item["itemCode"],
                        description=item["description"],
                        quantity=item["quantity"],
                        unit_price=Money.from_float(item["unitPrice"]),
                        tax_rate=TaxRate(TaxCode(item["taxCode"])),
                        nature=item["nature"],
                        unit=item.get("unit", "PCS"),
                        discount=Money.from_float(item.get("discount", 0.0)),
                        excise_tax_value=Money.from_float(item.get("exciseTaxValue", 0.0))
                    ))

                # 3. Assemble Full Payload (Domain Service)
                full_payload = PayloadAssembler.assemble(
                    tenant=tenant,
                    chain=chain,
                    buyer=outbox.payload.get("buyer", {}),
                    items=domain_items,
                    payment_mode=outbox.payload.get("paymentMode", "CASH"),
                    transaction_type=outbox.payload.get("transactionType", "B2C"),
                    document_type=outbox.payload.get("documentType", "INV")
                )
                
                # 4. Sign Payload
                signed_payload = await sign_payload(tenant_id, full_payload, tenant_repo)
                
                # 5. Actual EIMS registration
                response = await client.register_invoice(signed_payload)
                
                irn = response.get("irn") or (response.get("body") or {}).get("irn")
                qr_code = response.get("qrCode") or (response.get("body") or {}).get("qrCode")

                # 6. Update Entities (Rich Model)
                invoice.register(irn, qr_code, signed_payload)
                outbox.completed_at = datetime.utcnow()
                chain.last_irn = irn
                chain.last_signature = signed_payload.get("signature")
                
                await db.commit()
                
                invoice_registered_total.labels(tenant=tenant_id, status="success").inc()
                logger.info("Invoice processed successfully", invoice_id=invoice_id, tenant_id=tenant_id, irn=irn)
                
            except Exception as e:
                logger.error("EIMS registration failed", error=str(e), invoice_id=invoice_id)
                backoff = min(2 ** outbox.attempts, 300)
                outbox.attempts += 1
                outbox.next_retry_at = datetime.utcnow() + timedelta(seconds=backoff)
                await db.commit()
                invoice_registered_total.labels(tenant=tenant_id, status="error").inc()
                raise e

        # Use Redlock to ensure sequential processing per tenant
        try:
            await lock_service.with_lock(tenant_id, _submit)
        except Exception as e:
            logger.warning("Failed to acquire lock or processing error", error=str(e), tenant_id=tenant_id)
            raise

@celery_app.task(bind=True, max_retries=5)
def process_invoice_task(self, invoice_id: str):
    """Celery task to process a single invoice registration."""
    try:
        asyncio.run(_process_invoice_async(invoice_id))
    except Exception as exc:
        logger.info("Retrying task", invoice_id=invoice_id)
        raise self.retry(exc=exc, countdown=min(2 ** self.request.retries, 60))

@celery_app.task
def poll_outbox_task():
    """Periodic task to pick up stuck or unprocessed outbox entries."""
    async def _poll():
        async with async_session() as db:
            repo = SqlAlchemyInvoiceRepository(db)
            outbox_entries = await repo.get_pending_outbox(limit=50)
            for entry in outbox_entries:
                if entry.next_retry_at is None or entry.next_retry_at <= datetime.utcnow():
                    process_invoice_task.delay(str(entry.invoice_id))

    asyncio.run(_poll())
