import pytest
from src.domain.entities import Tenant, Invoice, TenantChain
import uuid

def test_tenant_chain_increment():
    chain = TenantChain(tenant_id=uuid.uuid4(), doc_number=10)
    new_doc = chain.increment_sequence()
    assert new_doc == 11
    assert chain.doc_number == 11

def test_invoice_registration_state():
    invoice = Invoice(
        id=uuid.uuid4(),
        status="PENDING"
    )
    assert not invoice.is_registered
    
    invoice.register(irn="test-irn", qr_code="test-qr", signed_payload={"test": "data"})
    
    assert invoice.status == "REGISTERED"
    assert invoice.irn == "test-irn"
    assert invoice.is_registered
    assert invoice.registered_at is not None

def test_invoice_failure_state():
    invoice = Invoice(status="PENDING")
    invoice.fail()
    assert invoice.status == "FAILED"
