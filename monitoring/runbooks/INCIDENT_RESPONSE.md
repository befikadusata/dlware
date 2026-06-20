# Dlware Incident Response Runbook

## Scope

This runbook defines triage and escalation steps for production alerts generated from Dlware metrics.

## Severity and Initial SLA

- `critical`: acknowledge within 5 minutes, mitigation started within 15 minutes
- `warning`: acknowledge within 30 minutes, mitigation started within 2 hours

## Alert Playbooks

### 1) `EIMSCircuitOpen` (critical)
- Meaning: EIMS dependency is failing and circuit breaker remained open > 5m.
- Immediate checks:
  - Confirm EIMS external availability and latency.
  - Check app logs for upstream auth/token errors.
  - Check worker queue growth in dashboard.
- Mitigation:
  - Keep fallback queueing active.
  - Validate token refresh and OpenBao signing dependencies.
  - If external outage confirmed, post incident status and increase queue processing visibility.
- Escalation:
  - Escalate to integration owner + operations lead if > 15m unresolved.

### 2) `QueueDepthHigh` (warning)
- Meaning: backlog exceeded threshold and sustained for 5m.
- Immediate checks:
  - Validate worker is running and healthy.
  - Check registration failure rate and retry behavior.
  - Verify DB/Redis health.
- Mitigation:
  - Scale worker replicas where available.
  - Investigate top error causes from logs.
  - Temporarily reduce intake rate if required.
- Escalation:
  - Escalate if queue continues growing for > 30m.

### 3) `ProcessingLatencyHigh` (warning)
- Meaning: p99 invoice processing latency above threshold for 5m.
- Immediate checks:
  - Compare app latency vs EIMS latency metrics.
  - Verify DB slow queries and lock contention.
  - Check CPU/memory saturation.
- Mitigation:
  - Tune batch sizes, retry policy, and worker concurrency.
  - Address bottlenecked dependency.
- Escalation:
  - Escalate if p99 remains high for > 30m.

### 4) `EIMSErrorRateHigh` (critical)
- Meaning: invoice registration error rate exceeded 10% for 5m.
- Immediate checks:
  - Confirm dominant error class (4xx vs 5xx vs timeout).
  - Check token/auth, signature, payload validation failures.
- Mitigation:
  - Roll back recent risky change if correlated.
  - Enable/verify fallback and retry protections.
- Escalation:
  - Escalate to engineering lead immediately if > 15m unresolved.

### 5) `LockAcquisitionFailures` (warning)
- Meaning: high lock acquisition failure rate indicates contention or Redis instability.
- Immediate checks:
  - Check Redis health and latency.
  - Check lock timeout/renewal settings and tenant-level hotspots.
- Mitigation:
  - Reduce contention and tune locking behavior.
  - Restart unhealthy Redis node only if needed and approved.

## Cross-Cutting Triage Steps

1. Identify impact: affected tenants, request volume, and duration.
2. Confirm timeline: when alert started, recent deploys/config changes.
3. Mitigate first, then root-cause.
4. Communicate status every 15 minutes for critical incidents.
5. Close with post-incident summary and action items.

## Escalation Contacts (to be filled)

- Primary on-call:
- Secondary on-call:
- Engineering lead:
- Product/operations stakeholder:
