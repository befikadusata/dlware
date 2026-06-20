-- Enable pgcrypto for gen_random_uuid() (PostgreSQL <14 compatibility)
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Tenant static configuration
CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tin VARCHAR(10) NOT NULL UNIQUE,
    legal_name VARCHAR(255) NOT NULL,
    vat_number VARCHAR(15),
    region VARCHAR(2) NOT NULL,
    wereda VARCHAR(4) NOT NULL,
    system_number VARCHAR(20) NOT NULL,
    system_type VARCHAR(50) NOT NULL DEFAULT 'POS',
    openbao_key_alias VARCHAR(100) NOT NULL,
    active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Sequential IRN chain per tenant
CREATE TABLE tenant_chains (
    tenant_id UUID PRIMARY KEY REFERENCES tenants(id),
    last_irn VARCHAR(50),
    doc_number BIGINT DEFAULT 0,
    last_signature VARCHAR(500),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Invoice records
CREATE TABLE invoices (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    idempotency_key VARCHAR(64) NOT NULL,
    doc_number BIGINT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    -- EIMS fields
    irn VARCHAR(50),
    qr_code TEXT,
    signed_payload JSONB,
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    submitted_at TIMESTAMPTZ,
    registered_at TIMESTAMPTZ,
    -- Audit
    UNIQUE(tenant_id, idempotency_key),
    UNIQUE(tenant_id, doc_number)
);

-- Transactional outbox
CREATE TABLE outbox (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    invoice_id UUID NOT NULL REFERENCES invoices(id),
    payload JSONB NOT NULL,
    attempts INT DEFAULT 0,
    next_retry_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Idempotency cache
CREATE TABLE idempotency_cache (
    key VARCHAR(64) PRIMARY KEY,
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    response JSONB NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ DEFAULT NOW() + INTERVAL '24 hours'
);

-- Row-Level Security
ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON invoices
    USING (tenant_id = current_setting('app.tenant_id')::UUID);
