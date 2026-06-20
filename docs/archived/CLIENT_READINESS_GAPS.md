# Dlware Client Readiness Gaps

**Version:** 1.0  
**Date:** May 4, 2026  
**Purpose:** Track product and operational gaps that must be closed for client onboarding, activation, and retention.

---

## 1. Prioritization Model

- `P0`: Blocks onboarding or safe production use.
- `P1`: Not blocking initial go-live, but hurts adoption/scale.
- `P2`: Improves competitiveness and efficiency after initial traction.

---

## 2. Gap Register

| ID | Priority | Gap | Why It Matters | Owner | Target Date | Success Metric |
|---|---|---|---|---|---|---|
| CRG-001 | P0 | Missing structured onboarding playbook | Clients cannot reliably self-onboard, high support dependency | Product + Customer Success | May 17, 2026 | 100% new tenants follow documented onboarding path |
| CRG-002 | P0 | No standardized sandbox-to-production checklist | Increased go-live failures and inconsistent readiness | Product + Engineering | May 17, 2026 | >=90% go-lives pass checklist on first attempt |
| CRG-003 | P0 | Incomplete integration starter kit (SDK + examples) | Slows partner and developer adoption | Developer Experience + Backend | June 28, 2026 | Time-to-first-successful-invoice < 1 day |
| CRG-004 | P0 | Limited operational self-service for failure recovery | Support and engineering become bottlenecks during incidents | Ops + Backend + Portal | June 14, 2026 | >=70% recoverable failures resolved without engineering intervention |
| CRG-005 | P1 | Pricing/plans and usage policy not fully productized | Sales friction and billing disputes | Product + Finance + Engineering | May 31, 2026 | Published plans + enforced limits for all active tenants |
| CRG-006 | P1 | Tenant-facing SLA/health visibility incomplete | Low client trust and reactive support model | Platform + Portal | May 31, 2026 | SLA dashboard live for all tenants |
| CRG-007 | P1 | Webhook management and diagnostics not mature | Integration teams cannot independently troubleshoot delivery issues | Backend + Portal | May 31, 2026 | >=90% webhook issue diagnosis from UI/logs |
| CRG-008 | P1 | RBAC/audit controls need enterprise hardening | Security/compliance concerns for larger clients | Security + Backend + Portal | May 31, 2026 | Role matrix + full audit coverage on sensitive actions |
| CRG-011 | P1 | Missing payment-link collection flow (Email/SMS + BirrLink) | Clients cannot use invoice-as-payment-request and auto-register to EIMS on payment | Product + Backend + Portal | June 14, 2026 | Paid invoices auto-submitted to EIMS with >99% success |
| CRG-009 | P2 | Connector ecosystem not yet established | Slower expansion through ERP/POS channels | Partnerships + Engineering | July 26, 2026 | At least one production-ready connector pilot |
| CRG-010 | P2 | Regulatory reporting UX not fully self-serve | Ongoing compliance work remains manual | Product + Portal | July 26, 2026 | Scheduled report exports used by pilot tenants |

---

## 3. P0 Immediate Actions (Next 2-6 Weeks)

1. Publish onboarding playbook + go-live checklist with explicit pass/fail criteria.
2. Deliver onboarding wizard and preflight checks in portal.
3. Deliver replay/recovery workflows for queued and failed invoices.
4. Finalize SDK minimum set (JS, Python) and canonical examples.

---

## 4. Dependency Notes

- EIMS sandbox and production credentials must be consistently available.
- OpenBao/Redis/PostgreSQL operational health and monitoring must remain stable.
- Product/Engineering/Support weekly triage cadence is required to keep targets realistic.

---

## 5. Review Cadence

- Weekly review every Monday.
- Update each gap status: `Not Started`, `In Progress`, `At Risk`, `Done`.
- Escalate any P0 item with >7 day slip against target date.

---

## 6. Definition of Client-Ready Baseline

Client-ready baseline is achieved when all of the following are true:

- All `P0` gaps are `Done`.
- At least 2 pilot tenants complete onboarding without engineering intervention.
- Dashboarded reliability and recovery metrics meet roadmap thresholds.
- Integration starter kit is sufficient for first invoice in sandbox within one business day.

---

**Document Owner:** Product + Engineering Leadership  
**Confidential - BirrLink Financial Technologies S.C.**
