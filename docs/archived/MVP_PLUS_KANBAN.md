# Dlware MVP+ Kanban Backlog

**Date:** May 4, 2026  
**Planning Window:** May 4, 2026 to July 26, 2026

Use this as a simple board in Linear, Trello, or any Kanban tool.

---

## Backlog

- `EPIC` Partner Console v1
- `EPIC` White-label basics (logo/name/theme)
- `EPIC` Advanced billing (upgrade/downgrade, billing invoices)
- `EPIC` Odoo connector pilot
- `EPIC` Regulatory reporting pack
- `TASK` Secrets rotation automation runbook hardening
- `TASK` Tenant retention/export/delete policy controls

---

## Next Up (Phase 1)

- `EPIC` Onboarding Wizard v1
- `STORY` Tenant setup flow for business profile
- `STORY` EIMS credential capture + validation
- `STORY` Certificate upload and signing readiness check
- `STORY` Go-live checklist with blocking rules

- `EPIC` Webhooks v1
- `STORY` Event model for `invoice.queued`, `invoice.registered`, `invoice.failed`
- `STORY` Signed webhook delivery
- `STORY` Retry policy + dead-letter handling
- `STORY` Webhook delivery logs in portal

- `EPIC` RBAC Baseline
- `STORY` Role model: Owner/Admin/Operator/Auditor
- `STORY` API permission middleware enforcement
- `STORY` Portal action-level access restrictions

---

## In Progress (Phase 2-3 queue)

- `EPIC` Billing Metering v1
- `STORY` Usage counters: invoices/API calls/retries
- `STORY` Plan limits: soft/hard threshold behavior
- `STORY` Overage counter and reporting primitives

- `EPIC` Tenant SLA Dashboard
- `STORY` Success rate + p95 latency metrics views
- `STORY` Queue age + failed invoice trend widgets
- `STORY` Tenant health summary panel

- `EPIC` Audit Trail v1
- `STORY` Immutable audit event schema
- `STORY` Track sensitive actions (credentials/replay/export)
- `STORY` Audit filters + CSV export

- `EPIC` Reconciliation v1
- `STORY` Middleware vs EIMS state comparison job
- `STORY` Mismatch classification and flags
- `STORY` Guided resolution actions

- `EPIC` Replay Tools
- `STORY` Single replay with safety validations
- `STORY` Bulk replay by status/date
- `STORY` Replay result reporting

- `EPIC` Incident Communication
- `STORY` Tenant-facing incident banner
- `STORY` ETA/status update workflow
- `STORY` Lightweight status page for API/queue/webhooks

- `EPIC` Payment-Triggered EIMS Submission (BirrLink)
- `STORY` Create invoice with payment intent and channel metadata (email/sms)
- `STORY` Payment-link dispatch service (Email/SMS templates + send logs)
- `STORY` BirrLink callback verification (signature + idempotency + replay protection)
- `STORY` Auto-submit to EIMS when payment is confirmed
- `STORY` Payment-to-invoice lifecycle timeline in portal

---

## Done Definition Queue (move here before Done)

- `CHECK` Feature has owner and acceptance criteria
- `CHECK` API/portal behavior covered by tests
- `CHECK` Monitoring and alerts added for feature
- `CHECK` Runbook/update docs included
- `CHECK` Security review completed for data/permissions
- `CHECK` Demo recorded or walkthrough documented

---

## Done

- `DOC` MVP+ Roadmap drafted and baselined (`MVP_PLUS_ROADMAP.md`)

---

## Suggested Labels

- `type:epic`, `type:story`, `type:task`, `type:check`
- `area:backend`, `area:portal`, `area:platform`, `area:ops`
- `priority:P0`, `priority:P1`, `priority:P2`
- `phase:1`, `phase:2`, `phase:3`, `phase:4`, `phase:5`

---

## Weekly Pull Priorities

1. Finish all `Phase 1` items before pulling Phase 2 work.
2. Pull only items that have clear acceptance criteria.
3. Keep WIP limits strict (recommended: max 2 epics, 6 stories in progress).
