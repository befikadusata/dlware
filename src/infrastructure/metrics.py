from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response
from typing import Optional

invoice_registered_total = Counter(
    'invoice_registered_total',
    'Counter of invoice registration attempts',
    ['tenant', 'status']
)

invoice_processing_duration = Histogram(
    'invoice_processing_duration_seconds',
    'Histogram of invoice processing time',
    ['tenant']
)

eims_circuit_state = Gauge(
    'eims_circuit_breaker_state',
    'Gauge of circuit breaker state (0=closed, 1=open, 2=half-open)',
    ['tenant']
)

eims_latency = Histogram(
    'eims_latency_seconds',
    'Histogram of EIMS API latency'
)

queue_depth = Gauge(
    'queue_depth',
    'Gauge of queued invoices',
    ['tenant']
)

lock_acquisition_failures_total = Counter(
    'lock_acquisition_failures_total',
    'Counter of failed distributed lock acquisitions',
    ['tenant']
)

def get_metrics():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
