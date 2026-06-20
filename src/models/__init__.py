"""Compatibility exports for model imports.

This package now owns both:
- ORM entities (from domain layer)
- API DTO schemas (invoice/tenant)
"""

from src.domain.entities import Tenant, TenantChain, Invoice, Outbox, IdempotencyCache
from src.infrastructure.database import Base
from src.models.invoice import InvoiceRequest, InvoiceResponse, InvoiceItem, BuyerDetails
from src.models.tenant import TenantOnboardRequest, TenantResponse

__all__ = [
    "Tenant",
    "TenantChain",
    "Invoice",
    "Outbox",
    "IdempotencyCache",
    "Base",
    "InvoiceRequest",
    "InvoiceResponse",
    "InvoiceItem",
    "BuyerDetails",
    "TenantOnboardRequest",
    "TenantResponse",
]
