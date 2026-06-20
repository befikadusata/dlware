from dataclasses import dataclass, field
from datetime import datetime
from src.domain.events.base import DomainEvent


@dataclass(frozen=True)
class InvoiceCreated(DomainEvent):
    invoice_id: str
    payload: dict
    # Note: DomainEvent fields are defined in base

@dataclass(frozen=True)
class InvoiceRegistered(DomainEvent):
    invoice_id: str
    irn: str

@dataclass(frozen=True)
class TenantOnboarded(DomainEvent):
    tenant_id: str
