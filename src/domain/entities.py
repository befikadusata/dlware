from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, BigInteger, Text, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from src.infrastructure.database import Base
from src.domain.value_objects.tin import Tin
from src.domain.value_objects.money import Money
from src.domain.value_objects.tax_rate import TaxRate, TaxCode
import uuid
from datetime import datetime
from typing import List, Dict, Any

class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tin = Column(String(10), unique=True, nullable=False)
    legal_name = Column(String(255), nullable=False)
    vat_number = Column(String(15))
    region = Column(String(2), nullable=False)
    wereda = Column(String(4), nullable=False)
    system_number = Column(String(20), nullable=False)
    system_type = Column(String(50), default='POS')
    openbao_key_alias = Column(String(100), nullable=False)
    eims_client_id = Column(String(100))
    eims_client_secret = Column(String(100))
    eims_api_key = Column(String(100))
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    invoices = relationship("Invoice", back_populates="tenant")
    chain = relationship("TenantChain", back_populates="tenant", uselist=False)

    def validate_tin(self):
        Tin(self.tin)

class TenantChain(Base):
    __tablename__ = "tenant_chains"
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), primary_key=True)
    last_irn = Column(String(50))
    doc_number = Column(BigInteger, default=0)
    last_signature = Column(String(500))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    tenant = relationship("Tenant", back_populates="chain")

    def increment_sequence(self) -> int:
        self.doc_number += 1
        return self.doc_number

class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    idempotency_key = Column(String(64), nullable=False)
    doc_number = Column(BigInteger, nullable=False)
    status = Column(String(20), default='PENDING')
    irn = Column(String(50))
    qr_code = Column(Text)
    signed_payload = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    submitted_at = Column(DateTime(timezone=True))
    registered_at = Column(DateTime(timezone=True))
    
    tenant = relationship("Tenant", back_populates="invoices")
    outbox = relationship("Outbox", back_populates="invoice", uselist=False)

    def register(self, irn: str, qr_code: str, signed_payload: Dict[str, Any]):
        self.status = "REGISTERED"
        self.irn = irn
        self.qr_code = qr_code
        self.signed_payload = signed_payload
        self.registered_at = datetime.utcnow()

    def fail(self):
        self.status = "FAILED"

    @property
    def is_registered(self) -> bool:
        return self.status == "REGISTERED"

class Outbox(Base):
    __tablename__ = "outbox"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    invoice_id = Column(UUID(as_uuid=True), ForeignKey("invoices.id"), nullable=False)
    payload = Column(JSONB, nullable=False)
    attempts = Column(Integer, default=0)
    next_retry_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    invoice = relationship("Invoice", back_populates="outbox")

class IdempotencyCache(Base):
    __tablename__ = "idempotency_cache"
    key = Column(String(64), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    response = Column(JSONB, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), server_default=func.now() + func.cast('24 hours', DateTime))
