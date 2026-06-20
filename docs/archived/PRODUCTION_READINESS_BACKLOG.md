# Production Readiness Backlog

**Project:** Dlware Middleware  
**Created:** April 30, 2026  
**Purpose:** Track issues blocking MVP production readiness after completion of Phase 5.

## Status Key
- `Open`: Not started
- `In Progress`: Actively being worked
- `Blocked`: Waiting on dependency/decision
- `Done`: Completed and verified

## Priority Key
- `P0`: Release blocker (must fix before production)
- `P1`: High risk (fix before production unless explicitly accepted)
- `P2`: Important but can be scheduled immediately after go-live

## Backlog Items

### DLW-001: Implement missing backend endpoints required by portal
- `Priority:` P0
- `Status:` Done
- `Phase Mapping:` Phase 5
- `Problem:` Portal pages call backend routes that are not implemented, causing major UI features to fail.
- `Missing Routes (minimum):`
  - `GET /v1/invoices` (list/filter/pagination)
  - `GET /v1/invoices/{id}`
  - `GET /v1/tenants`
  - `GET /v1/tenants/{id}`
  - `GET /v1/invoices/search?irn=...|docNumber=...`
- `Files Impacted:`
  - `src/main.py`
  - `src/models.py`
  - `portal/lib/api.js` (verify request/response contracts)
- `Acceptance Criteria:`
  - All listed routes are implemented and documented.
  - Portal pages `invoices`, `tenants`, `queue`, and `search` work end-to-end against backend.
  - Route tests cover success, not found, and validation cases.

### DLW-002: Replace stubbed invoice creation with persistent flow
- `Priority:` P0
- `Status:` Done
- `Phase Mapping:` Phase 1, Phase 3
- `Problem:` `POST /v1/invoices` currently returns a placeholder response and does not persist data or queue outbox processing.
- `Required Behavior:`
  - Validate and persist invoice record.
  - Allocate/validate document number chain per tenant.
  - Create outbox entry for worker processing.
  - Cache idempotent response.
  - Return actual persisted payload metadata (invoice ID/status/doc number).
- `Files Impacted:`
  - `src/main.py`
  - `src/models.py`
  - `src/idempotency_service.py`
  - `src/worker.py`
- `Acceptance Criteria:`
  - Invoice is stored in DB with correct tenant linkage and initial status.
  - Outbox row is created per submitted invoice.
  - Duplicate `Idempotency-Key` returns original response without duplicate writes.
  - Integration test verifies full request-to-db/outbox behavior.

### DLW-003: Replace stubbed tenant onboarding with DB-backed implementation
- `Priority:` P0
- `Status:` Done
- `Phase Mapping:` Phase 1, Phase 2
- `Problem:` Tenant onboarding endpoint returns hardcoded values (`temp-uuid`) instead of creating tenant data.
- `Required Behavior:`
  - Persist tenant profile.
  - Create unique OpenBao tenant key alias.
  - Initialize tenant chain row.
  - Return real persisted tenant values.
- `Files Impacted:`
  - `src/main.py`
  - `src/openbao_client.py`
  - `src/models.py`
- `Acceptance Criteria:`
  - New tenant is persisted and retrievable.
  - Key alias creation is attempted and failures are handled.
  - Duplicate TIN is rejected with RFC 7807-compliant error.

### DLW-004: Fix auth dependency import/runtime failure
- `Priority:` P0
- `Status:` Done
- `Phase Mapping:` Phase 4
- `Problem:` `HTTPBearer` and `HTTPAuthorizationCredentials` are used but not imported, breaking auth path at runtime.
- `Files Impacted:`
  - `src/auth.py`
- `Acceptance Criteria:`
  - Auth module imports resolve cleanly.
  - Protected route request with valid JWT succeeds.
  - Invalid/missing token returns proper 401 problem detail.

### DLW-005: Enforce and verify request validation + RFC 7807 handlers globally
- `Priority:` P1
- `Status:` Done
- `Phase Mapping:` Phase 4
- `Problem:` Validation middleware and custom validation exception handler are defined but not clearly registered globally.
- `Required Behavior:`
  - Attach JSON schema validation middleware for invoice route.
  - Register validation error handler consistently.
  - Ensure all error responses match RFC 7807 shape.
- `Files Impacted:`
  - `src/main.py`
  - `src/validation.py`
  - `src/error_handler.py`
- `Acceptance Criteria:`
  - Invalid payloads return structured problem details with field errors.
  - Test suite validates error schema consistency across routes.

### DLW-006: Stabilize readiness and dependency checks
- `Priority:` P1
- `Status:` Done
- `Phase Mapping:` Phase 4
- `Problem:` Readiness check currently uses raw SQL string execution and lacks comprehensive dependency probing.
- `Required Behavior:`
  - Use SQLAlchemy-safe query (`text("SELECT 1")`).
  - Validate Redis and OpenBao reachability in readiness checks.
  - Keep `/health` lightweight and `/ready` dependency-aware.
- `Files Impacted:`
  - `src/main.py`
  - `src/rate_limiter.py`
  - `src/openbao_client.py`
- `Acceptance Criteria:`
  - `/ready` fails when required dependencies are unavailable.
  - `/health` remains fast and does not require external systems.

### DLW-007: Raise automated test coverage to MVP threshold
- `Priority:` P0
- `Status:` Done
- `Phase Mapping:` Definition of Done
- `Problem:` Current tests are minimal and do not cover core API/service behavior; coverage target (>=80%) is not evidenced.
- `Required Test Scope:`
  - API route tests for create/list/get/search.
  - Auth and rate-limit tests.
  - Idempotency and outbox/worker behavior.
  - Validation and error formatting tests.
  - Portal API contract tests (or integration smoke tests).
- `Files Impacted:`
  - `tests/` (expand suite)
  - CI workflow for test enforcement
- `Acceptance Criteria:`
  - CI test job passes.
  - Coverage report shows `>=80%` for agreed modules.
  - Critical flows have integration tests, not only unit tests.

### DLW-008: Add CI pipeline to enforce build/test gates
- `Priority:` P1
- `Status:` Done
- `Phase Mapping:` Definition of Done, Phase 6 precursor
- `Problem:` No visible CI workflow enforcing backend tests, frontend build, and quality checks.
- `Required Behavior:`
  - Add GitHub Actions workflow for backend test + coverage + lint.
  - Add portal build verification.
  - Optional: container build smoke check.
- `Files Impacted:`
  - `.github/workflows/`
- `Acceptance Criteria:`
  - Pull requests fail if tests/build fail.
  - Coverage and lint reports are visible in CI output.

### DLW-009: Complete portal export support for documented formats
- `Priority:` P2
- `Status:` Done
- `Phase Mapping:` Phase 5
- `Problem:` Export endpoint currently supports CSV only, while task target mentions CSV/Excel export.
- `Required Behavior:`
  - Support Excel output (`.xlsx`) or revise scope/documentation.
  - Ensure large dataset handling is bounded and safe.
- `Files Impacted:`
  - `portal/pages/api/export.js`
- `Acceptance Criteria:`
  - User can export both CSV and XLSX successfully.
  - Exported columns are consistent with UI and API contracts.

### DLW-010: Secure production configuration defaults and secrets handling
- `Priority:` P1
- `Status:` Done
- `Phase Mapping:` Phase 1, Phase 2, Phase 4
- `Problem:` Current defaults include development-style secrets/tokens and may be unsafe for production if not overridden.
- `Required Behavior:`
  - Remove insecure defaults for JWT secret and OpenBao token usage patterns.
  - Enforce fail-fast startup for missing required production secrets.
  - Document secure env configuration matrix.
- `Files Impacted:`
  - `src/config.py`
  - `docker-compose.yml` (dev-only values clearly separated)
  - deployment docs
- `Acceptance Criteria:`
  - Production mode cannot start with placeholder secrets.
  - Security-sensitive env vars are documented and validated at startup.

### DLW-011: Establish actionable MVP observability and incident alerting
- `Priority:` P1
- `Status:` Done
- `Phase Mapping:` Phase 4 (MVP observability hardening)
- `Problem:` Current code exposes basic metrics/logging endpoints but lacks complete actionable monitoring and alerting needed to catch incidents early.
- `Required Behavior:`
  - Define and publish golden-signal dashboards (traffic, errors, latency percentiles, saturation).
  - Add queue/worker operational signals (queue depth, retry counts, worker failures).
  - Wire centralized log collection for JSON logs with correlation/request IDs.
  - Configure alert rules for high error rate, sustained latency degradation, readiness failures, and queue backlog growth.
  - Route alerts to an on-call channel (Slack/email/PagerDuty equivalent).
- `Files/Assets Impacted:`
  - Monitoring stack configs (Prometheus scrape/alerts, optional Grafana dashboards, log collector config)
  - Deployment manifests/compose overrides for observability services
  - Runbook/operations documentation
- `Acceptance Criteria:`
  - Alerts fire in a controlled test for each critical rule and notify the on-call channel.
  - Dashboards show real-time and 24h trend for API and worker health.
  - Runbook documents alert meanings, triage steps, and escalation path.
  - Observability setup is reproducible in staging and verified before production cutover.

## Recommended Execution Order
1. `DLW-004` auth runtime fix (quick unblock)
2. `DLW-001` missing route implementation
3. `DLW-002` invoice persistence/outbox flow
4. `DLW-003` tenant onboarding persistence
5. `DLW-005` validation + RFC 7807 consistency
6. `DLW-006` readiness hardening
7. `DLW-007` test coverage uplift
8. `DLW-008` CI enforcement
9. `DLW-010` security config hardening
10. `DLW-011` actionable observability + alerting
11. `DLW-009` export format completion

## Release Gate for MVP Production
MVP can be considered production-ready only when all `P0` items are `Done` and `P1` items are either `Done` or explicitly risk-accepted by stakeholders.
