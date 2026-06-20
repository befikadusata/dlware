# Monitoring Stack

This directory contains MVP observability assets for Dlware:

- Prometheus scrape + alert rules
- Alertmanager routing config (email target via Mailhog in dev)
- Grafana provisioning + dashboard
- Incident response runbook

## Start the stack

```bash
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d
```

## Endpoints

- App metrics: `http://localhost:8000/metrics`
- Prometheus: `http://localhost:9090`
- Alertmanager: `http://localhost:9093`
- Grafana: `http://localhost:3000` (`admin` / `admin`)
- Mailhog (alert email sink in dev): `http://localhost:8025`

## Alert Validation (staging/dev drill)

1. Start all services with monitoring compose override.
2. Confirm Prometheus target `dlware-app` is `UP`.
3. Trigger a test condition (for example, temporarily lower threshold and generate requests).
4. Verify alert appears in Prometheus alerts page.
5. Verify alert is routed to Alertmanager and visible in Mailhog inbox.
6. Follow runbook actions in `monitoring/runbooks/INCIDENT_RESPONSE.md`.
