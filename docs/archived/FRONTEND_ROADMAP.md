# Dlware Frontend Roadmap (MVP+)

**Version:** 1.0  
**Date:** May 4, 2026  
**Scope Window:** May 4, 2026 to July 26, 2026

---

## 1. Frontend Objective

Evolve the existing `portal` (Next.js) from basic operational screens into a production-grade customer experience covering onboarding, daily operations, observability, and partner workflows.

---

## 2. Current Baseline (Already in Repo)

- Dashboard page
- Invoices list + new invoice form
- Queue page
- Tenant page
- Search page
- Export endpoint integration

---

## 3. Phase Plan

## Phase 1 (Weeks 1-2: May 4-May 17, 2026)

### Theme
Foundational UX and onboarding readiness.

### Deliverables

1. **UI Foundation Refresh**
- Consistent design tokens (spacing, typography, color, status semantics).
- Shared UI primitives (button, input, table, badge, alert, modal, empty state).
- Mobile/responsive behavior pass on all existing pages.

2. **Onboarding Wizard v1 (UI)**
- Multi-step tenant onboarding flow.
- Credential and certificate form UX with inline validation.
- Preflight check results page (pass/fail with actionable messages).

3. **RBAC-Aware Navigation**
- Hide/disable actions per role (Owner/Admin/Operator/Auditor).
- Unauthorized state and route guard UX.

### Exit Criteria

- Existing pages use shared component primitives.
- Onboarding can be completed in portal without raw API usage.
- Role-based action visibility works across navigation and key actions.

---

## Phase 2 (Weeks 3-4: May 18-May 31, 2026)

### Theme
Tenant trust and daily visibility.

### Deliverables

1. **SLA Dashboard v1**
- Success rate, p95 latency, queue age, failed trends.
- Time range filter and tenant scope controls.

2. **Audit Trail v1 (UI)**
- Audit events table with filters (actor/action/date).
- Event detail drawer/modal.
- CSV export trigger UX.

3. **Webhook Management v1**
- Endpoint registration/edit form.
- Delivery log table (status, attempts, last error).
- Manual redelivery trigger for failed events.

### Exit Criteria

- Tenant can monitor core health from one dashboard.
- Auditable activity is searchable from UI.
- Webhook issues can be diagnosed/replayed from portal.

---

## Phase 3 (Weeks 5-6: June 1-June 14, 2026)

### Theme
Operational recovery and support efficiency.

### Deliverables

1. **Reconciliation Workspace v1**
- Mismatch list (middleware vs EIMS).
- Resolution actions and status tracking UI.

2. **Replay Console v1**
- Single replay flow with confirmation and guardrails.
- Bulk replay flow with scoped filters.
- Replay results summary with failed reasons.

3. **Incident and Status UX**
- In-app incident banner with live updates.
- Tenant-facing status page view for API/queue/webhooks.

4. **Payment Link and Collection UX (BirrLink)**
- Manual invoice flow option: send invoice as payment link via Email/SMS.
- Delivery state UI: sent, delivered (if available), failed, resent.
- Payment lifecycle timeline with gateway reference and timestamps.
- Auto-submission status to EIMS after payment confirmation.

### Exit Criteria

- Operations can recover failures from UI without DB intervention.
- Tenants can see incident status and recovery progress directly.

---

## Phase 4 (Weeks 7-8: June 15-June 28, 2026)

### Theme
Integrator and partner usability.

### Deliverables

1. **Developer Experience Section**
- API key management view.
- Quick-start docs panel and sample payload snippets.
- Webhook signature verification guidance page.

2. **Partner Console v1 (UI)**
- Multi-tenant switcher for partner operators.
- Assigned-tenant overview and health indicators.

3. **White-Label Controls v1**
- Brand settings: logo, name, theme accents.
- Preview mode for brand changes.

### Exit Criteria

- Partner user can manage multiple tenants from one UI.
- White-label customization is self-serve for basic branding.

---

## Phase 5 (Optional Weeks 9-12: June 29-July 26, 2026)

### Theme
Commercial polish.

### Deliverables

1. **Billing UI v1**
- Plan details, usage meter, limits and overage indicators.
- Upgrade/downgrade flow UX.

2. **Connector UX (Odoo Pilot)**
- Connector setup page and sync status cards.
- Error diagnostics and reconnect flow.

3. **Compliance Reporting UI**
- Scheduled export configuration screen.
- Download history and report status timeline.

### Exit Criteria

- Tenant can self-serve plan visibility and change actions.
- At least one connector can be configured and monitored via portal.

---

## 4. Frontend Quality Gates

- Accessibility pass on critical flows (keyboard navigation + labels).
- Responsive support for desktop and tablet minimum.
- Error/loading/empty states on all data-bound views.
- Telemetry for major user actions and failures.
- E2E smoke coverage for onboarding, invoice flow, replay, and webhook logs.

---

## 5. Frontend KPIs

1. Onboarding completion rate from UI: **>=85%**.
2. Median time to complete onboarding: **<20 minutes**.
3. % of invoice failures resolved without engineering help: **>=70%**.
4. Dashboard load p95: **<2.5 seconds** on standard tenant data.
5. Support tickets tied to UI confusion: **30% reduction trend**.
6. Payment-link send success rate from portal: **>=98%**.
7. Paid-to-registered visibility latency in UI: **<60 seconds**.

---

## 6. Ownership Suggestion

- **Frontend Team:** UX architecture, shared components, portal pages.
- **Backend Team:** API contracts, pagination/filter semantics, webhook/replay endpoints.
- **Platform/Ops:** telemetry, status feed, alert integrations.

---

## 7. Definition of Done (Frontend)

- Feature meets acceptance criteria and role-based behavior.
- UX states (loading/empty/error/success) implemented.
- Analytics hooks + test coverage added.
- Documentation/screenshot walkthrough updated.
