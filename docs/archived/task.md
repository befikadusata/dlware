# Dlware - Implementation Tasks

**Version:** 1.0  
**Date:** April 21, 2026

---

## Overview

This document outlines the implementation tasks for the Dlware middleware platform. Tasks are organized into phases with clear deliverables and dependencies.

---

## Phase 1: Core Engine

**Goal:** Database-backed FastAPI service with data models, outbox pattern, and EIMS client.

### Tasks

| # | Task | Description | Deliverable |
|---|------|-------------|-------------|
| [x] 1.1 | Database Setup | Set up PostgreSQL with schema (tenants, invoices, tenant_chains, outbox, idempotency_cache) | PostgreSQL schema SQL |
| [x] 1.2 | Config Management | Environment-based config for all services | config.py / .env |
| [x] 1.3 | Docker Compose Setup | Create docker-compose.yml with PostgreSQL, Redis, OpenBao, app service, mailhog (dev) | docker-compose.yml |
| [x] 1.4 | OpenBao Config | Configure OpenBao in docker-compose with dev policy | OpenBao configured |
| [x] 1.5 | EIMS Client | Python client for EIMS API (login, register, verify) | eims_client.py |
| [x] 1.6 | Invoice Model | Pydantic models for invoice request/response | models/invoice.py |
| [x] 1.7 | Tenant Model | Pydantic models for tenant onboarding | models/tenant.py |
| [x] 1.8 | Invoice CRUD | Basic CRUD endpoints for invoices | POST /v1/invoices |
| [x] 1.9 | Outbox Worker | Background worker to process queued invoices | Background worker |
| [x] 1.10 | Basic Tests | Unit tests for core functionality | test/ directory |

**Docker Compose Services:**
- `app` - FastAPI application
- `postgres` - PostgreSQL 15
- `redis` - Redis 7
- `openbao` - OpenBao 1.14
- `mailhog` - Email testing (dev)

**Estimated Duration:** 3 weeks

---

## Phase 2: Security (OpenBao Integration)

**Goal:** OpenBao Transit Engine integration for hash-based RSA signing.

### Tasks

| # | Task | Description | Deliverable |
|---|------|-------------|-------------|
| [x] 2.1 | Tenant Key Management | Create unique key alias per tenant | openbao_client.py |
| [x] 2.3 | Signing Service | Implement SHA512 → OpenBao sign flow | signing_service.py |
| [x] 2.4 | Certificate Storage | Store/retrieve certificates in OpenBao | certificate_service.py |
| [x] 2.5 | Key Rotation | Implement automatic key rotation | Rotation logic |
| [x] 2.6 | Token Management | Auto-refresh EIMS tokens | token_service.py |

**Estimated Duration:** 2 weeks

---

## Phase 3: Reliability

**Goal:** Redis Redlock, circuit breaker, idempotency, conflict resolution.

### Tasks

| # | Task | Description | Deliverable |
|---|------|-------------|-------------|
| [x] 3.1 | Redis Setup | Deploy Redis (Sentinel for HA) | Running Redis cluster |
| [x] 3.2 | Distributed Lock | Implement Redlock per tenant_id | lock_service.py |
| [x] 3.3 | Lock Auto-Renewal | Extend lock every 60s during processing | lock_service.py |
| [x] 3.4 | Idempotency | Implement Idempotency-Key handling | idempotency_service.py |
| [x] 3.5 | Circuit Breaker | Implement circuit breaker for EIMS calls | circuit_breaker.py |
| [x] 3.6 | Fallback Mode | Queue invoices when EIMS unavailable | Queue logic |
| [x] 3.7 | Conflict Resolution | Auto-sync with EIMS via verify endpoint | sync_service.py |

**Estimated Duration:** 2 weeks

---

## Phase 4: API Polish

**Goal:** JSON Schema validation, RFC 7807 errors, rate limiting, monitoring.

### Tasks

| # | Task | Description | Deliverable |
|---|------|-------------|-------------|
| [x] 4.1 | Request Validation | JSON Schema validation with detailed errors | Validation middleware |
| [x] 4.2 | Error Responses | RFC 7807 Problem Details format | Error handlers |
| [x] 4.3 | Rate Limiting | Per-tenant and global rate limits | Rate limiter |
| [x] 4.4 | Authentication | JWT-based auth for API access | Auth middleware |
| [x] 4.5 | Prometheus Metrics | Instrument all services | metrics.py |
| [x] 4.6 | Health Endpoints | /health, /ready, /metrics | Health routes |
| [x] 4.7 | Structured Logging | JSON logs with correlation IDs | Logging middleware |

**Estimated Duration:** 2 weeks

---

## Phase 5: Portal

**Goal:** Web dashboard for manual invoice entry, IRN tracking, queue management.

### Tasks

| # | Task | Description | Deliverable |
|---|------|-------------|-------------|
| [x] 5.1 | Frontend Setup | React/Vue project setup | Frontend app |
| [x] 5.2 | Invoice Dashboard | List, filter, search invoices | /invoices page |
| [x] 5.3 | Manual Entry | Create invoice via UI | /invoices/new |
| [x] 5.4 | Tenant Management | View/edit tenant profiles | /tenants page |
| [x] 5.5 | Queue Monitor | View queued/failed invoices | /queue page |
| [x] 6.6 | IRN Lookup | Search by IRN or document number | /search page |
| [x] 5.7 | Export | CSV/Excel export of invoices | Export feature |

**Estimated Duration:** 3 weeks

---

## Phase 6: Enterprise

**Goal:** Multi-region deployment, HSM integration, cloud KMS migration path.

### Tasks

| # | Task | Description | Deliverable |
|---|------|-------------|-------------|
| 6.1 | Kubernetes Setup | K8s manifests for all services | k8s/ directory |
| [x] 6.2 | CI/CD Pipeline | GitHub Actions for deployment | .github/workflows/ |
| 6.3 | PKCS#11 Integration | HSM support via PKCS#11 | PKCS#11 backend |
| 6.4 | Cloud KMS Adapter | Abstract signing for AWS/GCP/Azure | cloud_kms_client.py |
| 6.5 | Multi-Region | DNS failover, data replication | Multi-region config |
| 6.6 | Load Testing | k6 scripts for performance | tests/load/ |

**Estimated Duration:** 4 weeks

---

## Phase 6A: Production Readiness

**Goal:** Fix P0/P1 blockers to achieve MVP production readiness.

### Tasks

| # | Task | Description | Deliverable | Priority |
|---|------|-------------|-------------|----------|
| [x] DLW-004 | Fix auth import/runtime failure | Fix HTTPBearer import in auth.py | auth.py | P0 |
| [x] DLW-001 | Implement missing backend endpoints | GET /v1/invoices, /v1/tenants, /v1/invoices/search | src/main.py | P0 |
| [x] DLW-002 | Replace stubbed invoice creation with persistent flow | Persist invoice, outbox, idempotency | src/main.py, src/models.py | P0 |
| [x] DLW-003 | Replace stubbed tenant onboarding | Persist tenant, create OpenBao key, init chain | src/main.py, src/openbao_client.py | P0 |
| [x] DLW-007 | Raise test coverage to >=80% | Expand test suite for all core flows | tests/ | P0 |
| [x] DLW-005 | Enforce request validation + RFC 7807 | Register validation middleware globally | src/main.py | P1 |
| [x] DLW-006 | Stabilize readiness and dependency checks | Add Redis/OpenBao checks to /ready | src/main.py | P1 |
| [x] DLW-008 | Add CI pipeline enforcement | Enforce tests/build gates in CI | .github/workflows/ | P1 |
| [x] DLW-010 | Secure production configuration | Remove insecure defaults, enforce secrets | src/config.py | P1 |
| [x] DLW-011 | Establish MVP observability + alerting | Dashboards, alert rules, runbooks | monitoring/ | P1 |
| [x] DLW-009 | Complete portal export (Excel) | Add XLSX export support | portal/pages/api/export.js | P2 |

**Estimated Duration:** 3 weeks

---

## Task Dependencies

```
Phase 1 (Core)
    │
    ├── 1.1 → 1.2 → 1.3 → 1.4 → 1.5 → 1.6 → 1.7 → 1.8
    │
Phase 2 (Security)        Phase 3 (Reliability)
    │                            │                             
    └── 2.1 → 2.2 → 2.3 ───────┤
           └── 2.4 → 2.5 ───────┤
                  └── 2.6 ──────┼────→ 3.1 → 3.2 → 3.3 → ...
                                       │
Phase 4 (API Polish) ←──────────────────┘
    │
    └── 4.1 → 4.2 → 4.3 → 4.4 → 4.5 → 4.6 → 4.7
    
Phase 5 (Portal) ← Phase 4
    │
    └── 5.1 → 5.2 → 5.3 → 5.4 → 5.5 → 5.6 → 5.7

Phase 6 (Enterprise) ← Phase 5
    │
    └── 6.1 → 6.2 → 6.3 → 6.4 → 6.5 → 6.6
```

---

## Definition of Done

Each task is complete when:
- [ ] Code implemented
- [ ] Unit tests added (≥80% coverage)
- [ ] Code reviewed
- [ ] Documentation updated
- [ ] Deployed to staging environment

---

## Notes

- Phase 1-4 are required for MVP
- Phase 5 can run in parallel with Phase 4
- Phase 6 is for future scale

---

**Confidential - BirrLink Financial Technologies S.C.**
