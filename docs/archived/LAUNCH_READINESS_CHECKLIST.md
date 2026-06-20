# Dlware Launch Readiness Checklist

**Version:** 1.0  
**Date:** May 4, 2026  
**Intended Launch Window:** July 2026  
**Use:** Final go/no-go control sheet for MVP+ launch.

---

## 1. Status Rules

- `PASS`: Requirement met with verifiable evidence.
- `AT RISK`: Partially complete, launch impact identified.
- `FAIL`: Not met; launch blocked if gate is mandatory.

**Go-Live Rule:** All **P0** items must be `PASS`. Any **P1** item not `PASS` requires explicit written risk acceptance.

---

## 2. Launch Gate Summary

| Gate | Priority | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|
| Product Core | P0 | Product + Backend | FAIL |  |  |
| Payment-Triggered EIMS Flow (BirrLink) | P0 | Backend + Portal | FAIL |  |  |
| Security & Compliance | P0 | Security + Backend | FAIL |  |  |
| Reliability & Recovery | P0 | Platform + Backend | FAIL |  |  |
| Observability & On-Call | P0 | Platform/Ops | FAIL |  |  |
| QA & Release Engineering | P0 | Engineering | FAIL |  |  |
| Customer Onboarding Readiness | P0 | Product + CS | FAIL |  |  |
| Commercial Readiness | P1 | Product + Finance | AT RISK |  |  |
| Pilot Validation | P0 | Product + Engineering | FAIL |  |  |

---

## 3. Detailed Checklist

## A. Product Core

| ID | Priority | Checklist Item | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|---|
| LC-001 | P0 | Manual invoice creation from portal works end-to-end | Backend + Portal | FAIL |  |  |
| LC-002 | P0 | API invoice creation works end-to-end with idempotency | Backend | FAIL |  |  |
| LC-003 | P0 | Tenant onboarding (profile + credentials + key setup) works end-to-end | Backend + Portal | FAIL |  |  |
| LC-004 | P0 | Invoice lifecycle states are consistent and queryable (`PENDING/QUEUED/REGISTERED/FAILED`) | Backend | FAIL |  |  |

---

## B. Payment-Triggered EIMS Flow (BirrLink)

| ID | Priority | Checklist Item | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|---|
| LC-005 | P0 | Invoice can be issued as payment request via Email/SMS link | Portal + Backend | FAIL |  |  |
| LC-006 | P0 | BirrLink callback/webhook verification implemented (signature/authenticity) | Backend | FAIL |  |  |
| LC-007 | P0 | Callback idempotency and replay protection implemented | Backend | FAIL |  |  |
| LC-008 | P0 | Confirmed payment auto-triggers same EIMS registration pipeline as manual/API flows | Backend | FAIL |  |  |
| LC-009 | P0 | Payment-linked status timeline visible (`DRAFT -> SENT -> PAID -> REGISTERED/FAILED`) | Portal | FAIL |  |  |
| LC-010 | P1 | Delivery diagnostics and resend controls for Email/SMS links | Portal + Backend | AT RISK |  |  |

---

## C. Security and Compliance

| ID | Priority | Checklist Item | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|---|
| LC-011 | P0 | Production secrets required at startup (no insecure defaults in production mode) | Backend | FAIL |  |  |
| LC-012 | P0 | RBAC enforced for sensitive actions (credential updates, replay, export) | Backend + Portal | FAIL |  |  |
| LC-013 | P0 | Audit trail covers sensitive actions with actor/time/context | Backend + Portal | FAIL |  |  |
| LC-014 | P0 | Tenant data isolation validated for read/write APIs | Backend | FAIL |  |  |
| LC-015 | P1 | Data retention/export/delete controls documented and enforced | Product + Backend | AT RISK |  |  |

---

## D. Reliability and Recovery

| ID | Priority | Checklist Item | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|---|
| LC-016 | P0 | Outbox + worker processing reliable under retry conditions | Backend + Platform | FAIL |  |  |
| LC-017 | P0 | Reconciliation job detects and flags middleware/EIMS mismatches | Backend | FAIL |  |  |
| LC-018 | P0 | Replay tools recover failed/queued invoices without DB intervention | Backend + Portal | FAIL |  |  |
| LC-019 | P0 | Readiness checks fail correctly when DB/Redis/OpenBao dependencies fail | Backend | FAIL |  |  |
| LC-020 | P1 | Documented failure-mode playbooks tested (EIMS outage, callback delay, worker crash) | Ops | AT RISK |  |  |

---

## E. Observability and On-Call

| ID | Priority | Checklist Item | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|---|
| LC-021 | P0 | Dashboards for API health, queue depth, worker failures, payment flow health | Platform/Ops | FAIL |  |  |
| LC-022 | P0 | Alerts configured and tested (error rate, latency, queue backlog, readiness failures) | Platform/Ops | FAIL |  |  |
| LC-023 | P0 | Correlation IDs and structured logs available across API/worker/payment callback flow | Backend + Platform | FAIL |  |  |
| LC-024 | P1 | On-call rotation and escalation matrix documented and acknowledged | Ops + Leadership | AT RISK |  |  |

---

## F. QA and Release Engineering

| ID | Priority | Checklist Item | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|---|
| LC-025 | P0 | One-command local test bootstrap documented and working | Engineering | FAIL |  |  |
| LC-026 | P0 | CI validates backend tests, frontend lint/build, and fails on regressions | Engineering | FAIL |  |  |
| LC-027 | P0 | Coverage gate includes core invoice lifecycle modules (not only utility files) | Engineering | FAIL |  |  |
| LC-028 | P0 | End-to-end smoke tests pass for manual, API, and payment-triggered invoice flows | Engineering + QA | FAIL |  |  |
| LC-029 | P1 | Staging soak test completed (sustained load + recovery scenarios) | QA + Platform | AT RISK |  |  |

---

## G. Customer Onboarding and Support Readiness

| ID | Priority | Checklist Item | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|---|
| LC-030 | P0 | Onboarding playbook published (roles, steps, required inputs, timelines) | Product + CS | FAIL |  |  |
| LC-031 | P0 | Sandbox-to-production checklist published with pass/fail criteria | Product + Engineering | FAIL |  |  |
| LC-032 | P0 | Integration starter kit published (SDKs, webhook docs, sample payloads) | DX + Backend | FAIL |  |  |
| LC-033 | P1 | Support SOPs for top failure cases documented and trained | CS + Ops | AT RISK |  |  |

---

## H. Commercial and GTM Readiness

| ID | Priority | Checklist Item | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|---|
| LC-034 | P1 | Plans/pricing/overage policy finalized and approved | Product + Finance | AT RISK |  |  |
| LC-035 | P1 | SLA tiers and support commitments published | Product + CS | AT RISK |  |  |
| LC-036 | P1 | Contractual/legal terms reviewed for payment-link and callback workflows | Legal + Product | AT RISK |  |  |

---

## I. Pilot Validation (Final Pre-Launch Proof)

| ID | Priority | Checklist Item | Owner | Status | Evidence | Notes |
|---|---|---|---|---|---|---|
| LC-037 | P0 | At least 2 pilot tenants onboard without engineering intervention | Product + CS | FAIL |  |  |
| LC-038 | P0 | Pilot KPI: invoice success rate >99% (excluding external EIMS outages) | Engineering + Ops | FAIL |  |  |
| LC-039 | P0 | Pilot KPI: payment-confirmed to EIMS-registered >99% | Engineering + Ops | FAIL |  |  |
| LC-040 | P0 | Pilot KPI: majority of recoverable failures resolved without engineering | Ops + CS | FAIL |  |  |

---

## 4. Go/No-Go Decision Block

- **Decision Date:** ____________________
- **Decision:** `GO` / `NO-GO`
- **Approved By:** ____________________
- **P0 Exceptions (must be none for GO):** ____________________
- **P1 Risk Acceptances:** ____________________
- **Launch Conditions/Follow-ups:** ____________________

---

## 5. Weekly Review Cadence

- Review every Monday until launch decision.
- Update all `Status`, `Evidence`, and `Notes` fields.
- Escalate any `P0` item still `FAIL` within 14 days of target launch window.

---

**Document Owner:** Product + Engineering Leadership  
**Confidential - BirrLink Financial Technologies S.C.**
