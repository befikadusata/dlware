# Dlware Middleware - Technical Design Specification

## 1. Executive Summary

Dlware is a high-performance middleware designed to abstract the complexities of Ethiopia's Electronic Invoice Management System (EIMS). It provides a simplified REST API for businesses while handling strict requirements for **RSA signing (2048/3072/4096-bit)**, **linear IRN chaining**, and **tax compliance logic**.

### Tech Stack

| Layer | Technology | Version |
|-------|------------|---------|
| **Language** | Python | 3.11+ (3.12 recommended) |
| **API Framework** | FastAPI | 0.100+ |
| **Database** | PostgreSQL | 15+ |
| **Cache/Locks** | Redis | 7+ |
| **Key Management** | OpenBao | 1.14+ |
| **Background Jobs** | Celery + Redis | 5.3+ |
| **Validation** | Pydantic | 2.0+ |
| **API Docs** | Swagger/ReDoc | Built-in |
| **Dev Environment** | Docker Compose | Latest |
| **Production** | Kubernetes | 1.28+ |

---

## 2. Architecture

### 2.1 Architectural Pattern: Modular Monolith

Dlware follows a **Modular Monolith** architecture:

```
┌─────────────────────────────────────────────────────────────────┐
│                     DLWARE DEPLOYMENT                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │              Single Deployable Unit                      │   │
│   │                                                          │   │
│   │   ┌──────────────┐  ┌──────────────┐  ┌────────────┐   │   │
│   │   │   Invoice    │  │     KYB      │  │  Reporting │   │   │
│   │   │   Domain    │  │    Domain    │  │   Domain   │   │   │
│   │   └──────────────┘  └──────────────┘  └────────────┘   │   │
│   │                                                          │   │
│   │   ┌──────────────────────────────────────────────────┐  │   │
│   │   │           Shared Infrastructure                   │  │   │
│   │   │  PostgreSQL │ Redis │ OpenBao │ EIMS Client      │  │   │
│   │   └──────────────────────────────────────────────────┘  │   │
│   │                                                          │   │
│   └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐           │
│   │   API       │  │   Worker    │  │   Admin     │           │
│   │   Gateway   │  │   Pool      │  │   Portal    │           │
│   └─────────────┘  └─────────────┘  └─────────────┘           │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

**Why Modular Monolith:**
- Single deployment unit (simpler operations)
- Clear domain boundaries (Invoice, KYB, Reporting)
- Shared database (transactional consistency)
- Can migrate to microservices later (Phase 6)
- Fast development velocity

**Domain Modules:**

| Domain | Responsibility | Boundaries |
|--------|---------------|------------|
| **Invoice** | Registration, chaining, IRN | tenant_id |
| **KYB** | Tenant onboarding, profiles | tenant_id |
| **Reporting** | Analytics, exports | tenant_id |
| **Signing** | Cryptographic operations | tenant_id |

### 2.2 System Architecture

### 2.3 Component Overview
The system follows a microservices architecture optimized for data integrity and security.

```mermaid
graph TD
    Client[POS/ERP Client] -->|Simplified JSON| Gateway[API Gateway]
    Gateway -->|Auth & Rate Limit| InvoiceService[Invoice Service]
    InvoiceService -->|1. Store Pending| DB[(PostgreSQL)]
    InvoiceService -->|2. Request Sign| Signer[Signer Service]
    Signer -->|3. Hash| OpenBao[OpenBao Transit]
    OpenBao -->|4. Signed Hash| Signer
    Signer -->|5. Signature| InvoiceService
    InvoiceService -->|6. Submit| EIMS[MoR EIMS API]
    EIMS -->|7. IRN / QR| InvoiceService
    InvoiceService -->|8. Update State| DB
    InvoiceService -->|9. Final Response| Client
```

---

## 3. Core Engine: The "Sequential Manager"

### 3.1 The Sequential Bottleneck
EIMS requires that each invoice for a specific TIN must reference the `PreviousIrn` of the immediately preceding invoice. This creates a linear dependency that prevents traditional parallel processing.

### 3.2 Distributed Lock Strategy (Redlock)
To maintain integrity across multiple worker nodes:
1.  **Acquire Lock:** Before processing an invoice, a worker must acquire a distributed lock in Redis keyed by `tenant_id`.
2.  **Strict FIFO:** Invoices for the same tenant are processed sequentially.
3.  **Concurrency:** Invoices for *different* tenants are processed in parallel across the cluster.
4.  **Lock Timeout:** 180 seconds with automatic renewal every 60 seconds.
5.  **Redis HA:** Redis Sentinel or Cluster mode for redundancy.

```python
# Pseudo-code for Sequential Processing
async def process_invoice(tenant_id, invoice_data):
    lock_key = f"lock:tenant:{tenant_id}"
    lock = redis.lock(lock_key, timeout=180, blocking_timeout=5)
    
    async with lock:
        async def renew_cb():
            await lock.extend(60)
        
        renew_task = asyncio.create_task(renew_cb())
        try:
            state = await db.tenant_chains.find_one(tenant_id)
            
            payload = build_eims_payload(invoice_data, state)
            signed_req = await signer_service.sign(payload)
            
            response = await circuit_breaker.call(eims_api.register, signed_req)
            
            await db.tenant_chains.update(tenant_id, {
                "last_irn": response.irn,
                "doc_number": state.doc_number + 1
            })
        finally:
            renew_task.cancel()
```

---

## 4. Security Design: "Zero-Key Exposure"

### 4.1 Key Management: OpenBao Transit Engine
Private keys are **never** stored on disk or in environment variables.
- **Storage:** Keys are managed by **OpenBao** (open-source fork of HashiCorp Vault, MPL 2.0 licensed). Keys live in the Vault's Transit Engine.
- **Operation:** The Signer Service sends a SHA-512 hash to OpenBao. OpenBao signs the hash internally and returns only the signature.
- **Isolation:** If the application server is compromised, the attacker cannot extract the private keys.
- **HSM Support:** OpenBao supports PKCS#11 for hardware HSM integration when ready.
- **Future Migration:** Cloud KMS (AWS/GCP/Azure) can be added later with minimal code changes via the Transit Engine abstraction.

### 4.2 Multi-Tenancy & Data Isolation
- **Logical Isolation:** Row-Level Security (RLS) in PostgreSQL ensures one tenant cannot query another's invoices.
- **Cryptographic Isolation:** Each tenant has a unique OpenBao Key Alias (e.g., `tenant/{tenant_id}/sign-key`).
- **Key Rotation:** Automatic key rotation via OpenBao's key versioning. Old signatures remain verifiable.

### 4.3 Key Rotation Strategy
- **Automatic Rotation:** Keys rotate annually (configurable) via OpenBao.
- **Zero-Downtime:** New keys are created before old keys expire.
- **Rekey Process:** Tenant must re-sign pending invoices with new key within grace period.
- **Audit Trail:** All key operations logged in OpenBao audit backend.

---

## 5. Reliability & Scaling

### 5.1 Idempotency
Every write operation requires an `Idempotency-Key` header.
- Keys are stored in PostgreSQL with unique constraint.
- Keys expire after 24 hours.
- Duplicate requests return the cached response without re-processing.

### 5.2 Transactional Outbox Pattern
To prevent data loss during EIMS downtime:
1.  **Stage:** Invoices are marked as `PENDING` in the database within a transaction.
2.  **Outbox:** An outbox entry is written atomically in the same transaction.
3.  **Submit:** The background worker reads the outbox and attempts EIMS registration.
4.  **Finalize:** Upon success, status changes to `REGISTERED` and outbox entry marked complete.
5.  **Retry:** If EIMS is down, exponential backoff (1s, 2s, 4s... max 5min) maintains FIFO order.

### 5.3 Circuit Breaker
EIMS calls are protected by a circuit breaker:
- **Closed State:** Normal operation. Calls pass through.
- **Open State (after 5 failures):** Fail fast, return HTTP 503.
- **Half-Open State (after 30s):** Allow test request to check recovery.
- **Failure Types:** HTTP 5xx, timeout (>30s), connection errors.

### 5.4 Fallback Mode (Extended Outage)
When EIMS is unavailable for >10 minutes:
1.  **Queue Mode:** New invoices are queued locally with status `QUEUED`.
2.  **Batch Submit:** When EIMS recovers, batch process queued invoices.
3.  **TAT Calculation:** Time-to-acknowledge tracking continues.
4.  **Manual Override:** Admin can export queued invoices as CSV for manual submission.

### 5.5 Conflict Resolution & Auto-Sync
When middleware and EIMS go out of sync:
1.  **Detection:** Status remains `PENDING` for >5 minutes.
2.  **Verify:** System calls `GET /v1/verify/{doc_number}` to EIMS.
3.  **Heal:** If EIMS confirms registration, update local state with correct IRN.
4.  **Conflict:** If IRN differs, log anomaly and alert ops team (potential tampering).

---

## 6. API Specification & Payload Assembly

### 6.1 Tenant Profile Management
To minimize integration errors, businesses register their "Static Profile" once during onboarding.

**Stored Static Data:**
- **SellerDetails:** TIN, Legal Name, VAT Number, Contact Info, Address.
- **SourceSystem:** System Number, System Type, Default Cashier/Salesperson.
- **Security:** INSA Certificate (Stored in KMS).

### 6.2 The "Payload Assembler" Logic
When an API request is received, the middleware performs the following assembly:

1. **Identity:** Extracts `tenant_id` from the Bearer Token.
2. **Retrieve Static Info:** Fetches the business's registered address and system details.
3. **Retrieve State:** Fetches the next `DocumentNumber` and the `PreviousIrn` from the sequence manager.
4. **Merge:** Combines the incoming "Dynamic Data" (Buyer & Items) with the "Static Profile" and "Current State".
5. **Calculate:** Uses the platform's precision engine (Decimal) to calculate totals, taxes, and line amounts.
6. **Sign:** Sends the final JSON to the Signer Service for KMS-based RSA signing.

### 6.3 Simplified Invoice Registration
**Endpoint:** `POST /v1/invoices`

**Headers:**
```
Authorization: Bearer {jwt_token}
Idempotency-Key: {uuid}  # Required, max 64 chars
Content-Type: application/json
```

**Minimal Dynamic Request:**
```json
{
  "buyer": {
    "tin": "0088514835",
    "legalName": "Buyer Name",
    "region": "1",
    "wereda": "13"
  },
  "items": [
    {
      "itemCode": "PROD-001",
      "description": "Premium Service",
      "unitPrice": 1200.00,
      "quantity": 1
    }
  ],
  "paymentMode": "CASH"
}
```
*Note: The platform handles VAT calculation (defaulting to VAT15), sequential numbering, and previous IRN linking automatically.*

**Schema Validation:** All requests validated against JSON Schema. Invalid requests return HTTP 400 with detailed field errors.

### 6.4 RFC 7807 Error Responses
All errors follow Problem Details format:

```json
{
  "type": "https://ebridge.local/errors/validation",
  "title": "Validation Error",
  "status": 400,
  "detail": "Request validation failed",
  "instance": "/v1/invoices",
  "extensions": {
    "errors": [
      {"field": "buyer.tin", "message": "TIN must be exactly 10 digits"},
      {"field": "items[0].quantity", "message": "Must be greater than 0"}
    ]
  }
}
```

**Error Code Reference:**

| HTTP Status | Type URI | Description |
|-------------|----------|-------------|
| 400 | `/errors/validation` | Request validation failed |
| 401 | `/errors/unauthorized` | Invalid or missing token |
| 403 | `/errors/forbidden` | Tenant not authorized for operation |
| 404 | `/errors/not-found` | Resource not found |
| 409 | `/errors/conflict` | Duplicate idempotency key with different payload |
| 422 | `/errors/business-rule` | Business rule violation |
| 429 | `/errors/rate-limit` | Rate limit exceeded |
| 500 | `/errors/internal` | Internal server error |
| 503 | `/errors/eims-unavailable` | EIMS service unavailable (circuit open) |

### 6.5 Rate Limiting
- **Per-Tenant:** 100 requests/minute (configurable)
- **Global:** 10,000 requests/minute
- **Exceeding:** HTTP 429 with `Retry-After` header

---

## 7. Data Models

### 7.1 Core Tables

```sql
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
```

---

## 8. Implementation Roadmap

| Phase | Focus | Key Deliverable |
|-------|-------|-----------------|
| **Phase 1** | Core Engine | Database-backed FastAPI service with data models, outbox pattern, and EIMS client. |
| **Phase 2** | Security | OpenBao Transit Engine integration for hash-based RSA signing, key rotation. |
| **Phase 3** | Reliability | Redis Redlock with auto-renewal, circuit breaker, idempotency, conflict resolution. |
| **Phase 4** | API Polish | JSON Schema validation, RFC 7807 errors, rate limiting, monitoring. |
| **Phase 5** | Portal | Web dashboard for manual invoice entry, IRN tracking, and queue management. |
| **Phase 6** | Enterprise | Multi-region deployment, HSM integration (PKCS#11), cloud KMS migration path. |

---

## 9. Monitoring & Observability

### 8.1 Metrics (Prometheus)
- `invoice_registered_total{tenant, status}` - Counter of registration attempts
- `invoice_processing_duration_seconds{tenant}` - Histogram of processing time
- `eims_circuit_breaker_state{tenant}` - Gauge (0=closed, 1=open, 2=half-open)
- `eims_latency_seconds` - Histogram of EIMS API latency
- `queue_depth{tenant}` - Gauge of queued invoices

### 8.2 Alerting Rules
| Alert | Condition | Severity |
|-------|-----------|----------|
| EIMS Circuit Open | Circuit breaker open > 5 min | Critical |
| Queue Depth High | > 1000 pending invoices | Warning |
| Processing Latency | p99 > 30s for 5 min | Warning |
| EIMS Error Rate | > 10% errors for 5 min | Critical |
| Lock Acquisition Failed | > 50 lock failures/min | Warning |

### 8.3 Logging
- Structured JSON logs (JSON Lines format)
- Correlation ID: `X-Request-ID` propagated through all services
- Sensitive data masking (TIN, signatures)

**Confidential - BirrLink Financial Technologies S.C.**
