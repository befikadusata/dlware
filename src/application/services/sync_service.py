from datetime import datetime, timedelta
import logging
from src.domain.repositories.invoice_repository import InvoiceRepository
from src.infrastructure.eims_client import EIMSClient
from src.infrastructure.circuit_breaker import circuit_breaker

logger = logging.getLogger(__name__)

class SyncService:
    def __init__(self, invoice_repo: InvoiceRepository, eims_client: EIMSClient):
        self.invoice_repo = invoice_repo
        self.eims_client = eims_client
        self.fallback_threshold_minutes = 10
        self.conflict_threshold_minutes = 5

    async def check_fallback_mode(self) -> bool:
        pending = await self.invoice_repo.get_pending_older_than(self.fallback_threshold_minutes, limit=1)
        return len(pending) > 0

    async def queue_invoice(self, invoice_id: str):
        await self.invoice_repo.update_status(invoice_id, "QUEUED")
        logger.info(f"Invoice {invoice_id} queued due to EIMS unavailability")

    async def process_queued_invoices(self):
        queued = await self.invoice_repo.get_queued(limit=50)
        for invoice in queued:
            try:
                # We need the signed payload, which is in the entity
                response = await circuit_breaker.call(
                    self.eims_client.register_invoice, invoice.signed_payload
                )
                await self.invoice_repo.update_status(
                    str(invoice.id),
                    "REGISTERED",
                    irn=response.get("irn"),
                    registered_at=datetime.utcnow()
                )
                logger.info(f"Queued invoice {invoice.id} registered successfully")
            except Exception as e:
                logger.error(f"Failed to process queued invoice {invoice.id}: {e}")

    async def resolve_conflicts(self):
        conflicts = await self.invoice_repo.get_pending_older_than(self.conflict_threshold_minutes, limit=50)
        for invoice in conflicts:
            try:
                verify_result = await self.eims_client.verify_invoice(str(invoice.doc_number))
                if verify_result.get("status") == "A":
                    await self.invoice_repo.update_status(
                        str(invoice.id),
                        "REGISTERED",
                        irn=verify_result.get("irn"),
                        registered_at=datetime.utcnow()
                    )
                    logger.info(f"Conflict resolved for invoice {invoice.id}")
            except Exception as e:
                logger.error(f"Conflict resolution failed for invoice {invoice.id}: {e}")
