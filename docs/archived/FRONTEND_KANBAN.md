# Dlware Frontend Kanban Backlog

**Date:** May 4, 2026  
**Planning Window:** May 4, 2026 to July 26, 2026

---

## Backlog

- `EPIC` Billing UI v1 (plan + usage + overage)
- `EPIC` Connector UX (Odoo pilot)
- `EPIC` Compliance reporting screens
- `EPIC` Partner console enhancements
- `TASK` Localization readiness (format/date/number handling)
- `TASK` Advanced accessibility remediation

---

## Next Up (Phase 1)

- `EPIC` UI Foundation Refresh
- `STORY` Define design tokens and status color semantics
- `STORY` Build shared components: button/input/table/badge/modal/alert
- `STORY` Responsive cleanup for dashboard, invoices, queue, tenants, search
- `STORY` Standardize empty/loading/error patterns

- `EPIC` Onboarding Wizard v1 (UI)
- `STORY` Stepper flow: company profile -> credentials -> certificate -> preflight
- `STORY` Inline validation and masked secret fields
- `STORY` Preflight results screen with actionable errors
- `STORY` Go-live completion page

- `EPIC` RBAC-aware UX
- `STORY` Role-based nav visibility
- `STORY` Action guards (replay/export/credentials)
- `STORY` Unauthorized route state component

---

## In Progress (Phase 2-3 queue)

- `EPIC` SLA Dashboard v1
- `STORY` KPI cards for success rate/p95/queue age
- `STORY` Trend charts with time filters
- `STORY` Tenant health summary strip

- `EPIC` Audit Trail v1 (UI)
- `STORY` Audit events table with filters
- `STORY` Event details drawer
- `STORY` CSV export UX

- `EPIC` Webhook Management v1
- `STORY` Endpoint create/edit form
- `STORY` Delivery logs table
- `STORY` Manual redelivery action

- `EPIC` Reconciliation Workspace v1
- `STORY` Mismatch list + severity tags
- `STORY` Resolution action panel
- `STORY` Resolution history timeline

- `EPIC` Replay Console v1
- `STORY` Single replay confirmation flow
- `STORY` Bulk replay scoped by date/status
- `STORY` Replay summary results panel

- `EPIC` Incident and Status UX
- `STORY` In-app incident banner
- `STORY` Status page tiles for API/queue/webhooks
- `STORY` Incident update feed

- `EPIC` Payment Link Collection UX (BirrLink)
- `STORY` Add send-via-email/sms option on manual invoice create flow
- `STORY` Payment-link delivery status badges and resend action
- `STORY` Payment status timeline (draft/sent/paid/registered/failed)
- `STORY` Gateway callback result surface and failure reason hints

---

## Review/QA Queue

- `CHECK` Role matrix validated across all key actions
- `CHECK` Core flows tested on mobile/tablet breakpoints
- `CHECK` Accessibility pass for onboarding and invoice workflows
- `CHECK` Error states validated with backend failure simulations
- `CHECK` Telemetry events emitted for critical actions

---

## Done

- `DOC` Frontend roadmap documented (`FRONTEND_ROADMAP.md`)

---

## Suggested Labels

- `type:epic`, `type:story`, `type:task`, `type:check`
- `area:frontend`, `area:ux`, `area:design-system`
- `priority:P0`, `priority:P1`, `priority:P2`
- `phase:1`, `phase:2`, `phase:3`, `phase:4`, `phase:5`

---

## WIP Policy

1. Max 2 frontend epics active at a time.
2. Max 6 frontend stories in progress.
3. Pull new UI work only when acceptance criteria is written.
