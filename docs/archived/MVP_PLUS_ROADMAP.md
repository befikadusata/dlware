# Dlware MVP+ Product Roadmap (8-12 Weeks)

**Version:** 1.0  
**Date:** May 4, 2026  
**Scope Window:** May 4, 2026 to July 26, 2026 (optional extension through Week 12)

---

## 1. Objective

Move Dlware from a technically functional middleware into a commercially sellable product by adding onboarding, tenant-facing operations, monetization controls, and enterprise trust features.

---

## 2. Outcomes by End of Roadmap

- Tenants can self-onboard with minimal support intervention.
- Platform supports usage-based plan enforcement and billing readiness.
- Ops and customers have clear visibility into reliability and incidents.
- Enterprise customers get auditability, role separation, and control features.
- Integrators can adopt quickly with SDKs and documented event hooks.
- Tenants can issue payment-linked invoices via Email/SMS and auto-submit to EIMS after confirmed BirrLink payment.

---

## 3. Timeline Overview

- **Phase 1 (Weeks 1-2):** May 4-May 17, 2026
- **Phase 2 (Weeks 3-4):** May 18-May 31, 2026
- **Phase 3 (Weeks 5-6):** June 1-June 14, 2026
- **Phase 4 (Weeks 7-8):** June 15-June 28, 2026
- **Phase 5 (Optional Weeks 9-12):** June 29-July 26, 2026

---

## 4. Phase Plan

## Phase 1 (Weeks 1-2: May 4-May 17, 2026)

### Features

1. **Onboarding Wizard v1**
- Guided tenant setup for business profile, EIMS credentials, and certificate upload.
- Preflight validation checks: auth, signing, sample invoice dry-run.
- Go-live readiness checklist with blocking errors.

2. **Webhooks v1**
- Lifecycle events: `invoice.queued`, `invoice.registered`, `invoice.failed`.
- Delivery retry logic, signed payloads, and delivery logs in portal.

3. **RBAC Baseline**
- Roles: Owner, Admin, Operator, Auditor.
- Restrict high-risk actions (credentials update, replay, export).

### Exit Criteria

- New tenant can self-onboard without engineering support.
- Webhook delivery success (including retries) reaches >=90%.
- Role permissions enforced across API and portal.

---

## Phase 2 (Weeks 3-4: May 18-May 31, 2026)

### Features

1. **Billing Metering v1**
- Track per-tenant usage: invoices processed, API calls, queued retries.
- Implement plan limits (soft/hard) and overage counters.

2. **Tenant SLA Dashboard**
- Tenant-visible metrics: success rate, p95 latency, queue age, failed trend.
- Surface near-real-time health indicators in portal.

3. **Audit Trail v1**
- Immutable logs for sensitive actions.
- Filter by actor, action type, and date; export CSV.

### Exit Criteria

- Each tenant has usage visibility and enforceable limits.
- SLA metrics are visible without support ticket dependency.
- Compliance-relevant actions are auditable end-to-end.

---

## Phase 3 (Weeks 5-6: June 1-June 14, 2026)

### Features

1. **Reconciliation v1**
- Compare middleware invoice state with EIMS verification state.
- Detect mismatches and guide resolution workflow.

2. **Self-Serve Replay Tools**
- Retry failed/queued invoices with safety checks.
- Bulk replay by status and date range.

3. **Incident Communication**
- Tenant-facing incident banner and ETA/status updates.
- Lightweight status page for API, queue processing, and webhook delivery.

4. **Payment-Triggered EIMS Submission (BirrLink)**
- Create invoice with payment intent and payment-link metadata.
- Send payer-facing invoice/payment link via Email and SMS.
- Listen to BirrLink payment confirmation callback/webhook and verify signature/idempotency.
- On confirmed payment, trigger the same EIMS submission pipeline used by manual/API invoice creation.
- Persist end-to-end status timeline: `DRAFT -> SENT -> PAID -> REGISTERED` (or `FAILED`).

### Exit Criteria

- Most failures are recoverable without code/database intervention.
- Tenants can view platform condition and incident updates in real time.

---

## Phase 4 (Weeks 7-8: June 15-June 28, 2026)

### Features

1. **Integration Pack v1**
- Official SDKs: Python and JavaScript.
- OpenAPI/Postman examples for common invoice flows.

2. **Partner Features v1**
- White-label basics (name/logo/theme).
- Partner console for managing assigned tenants.

3. **Security and Compliance Hardening**
- Secret rotation automation and runbooks.
- Tenant-level retention and export/delete controls.

### Exit Criteria

- One external partner integrates in <3 days.
- Security/compliance controls are documented and validated.

---

## Phase 5 (Optional Weeks 9-12: June 29-July 26, 2026)

### Features

1. **Advanced Billing**
- Plan upgrade/downgrade self-service.
- Automated invoice generation and payment integration.

2. **Connector Pilot**
- Odoo connector for draft import, submit, and status sync.

3. **Regulatory Reporting Pack**
- Scheduled compliance exports and monthly summaries.

### Exit Criteria

- First paying tenants active on metered plans.
- At least one prebuilt connector operating in production.

---

## 5. Cross-Phase KPIs (Weekly Tracking)

1. Tenant onboarding lead time: **<1 day**.
2. Invoice success rate (excluding EIMS outages): **>99%**.
3. p95 invoice submit latency (EIMS healthy): **<3 seconds**.
4. Mean time to resolution for failed invoices: **<2 hours**.
5. Support tickets per tenant per month: **30% reduction trend**.
6. Payment-link collection success rate (sent to paid): **baseline + weekly improvement**.
7. Paid-to-EIMS-registration success rate: **>99%**.

---

## 6. Suggested Delivery Ownership

1. **Backend/API Team**
- Onboarding validations, webhooks, reconciliation, replay workflows.

2. **Portal/UI Team**
- Onboarding wizard UX, SLA dashboards, audit and incident views.

3. **Platform/Ops Team**
- Metering pipeline, status page, alerting/incident communication, secrets hardening.

---

## 7. Dependencies and Assumptions

- EIMS sandbox and production credentials are available for testing and go-live.
- OpenBao, Redis, and PostgreSQL environments are stable and monitored.
- Product and engineering have weekly prioritization cadence for scope control.
- Customer success/support process is available for onboarding and incident escalation.

---

## 8. Risks and Mitigations

1. **Risk:** EIMS instability impacts KPI baselines.  
**Mitigation:** Separate internal reliability KPIs from external dependency outages.

2. **Risk:** Billing rollout without clear packaging causes rework.  
**Mitigation:** Finalize pricing/packaging assumptions before Phase 2 completion.

3. **Risk:** RBAC and audit trail gaps block enterprise deals.  
**Mitigation:** Treat RBAC/audit as non-optional controls by end of Phase 2.

---

## 9. Definition of Done for MVP+

- All Phase 1-4 exit criteria met.
- KPI dashboard in place with weekly review rhythm.
- At least one production tenant operating on the new onboarding + ops flow.
- At least one partner/integrator validated with SDK + webhook integration.

---

**Document Owner:** Product and Engineering Leadership  
**Confidential - BirrLink Financial Technologies S.C.**
