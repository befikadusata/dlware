from fastapi import APIRouter, Depends
from src.interfaces.http.dependencies import get_invoice_repo, get_openbao_client
from src.domain.repositories.invoice_repository import InvoiceRepository
from src.infrastructure.openbao_client import OpenBaoClient
from src.config import settings
from src.interfaces.http.error_handler import raise_problem
from src.infrastructure.logging_config import get_logger
from src.infrastructure.metrics import get_metrics

logger = get_logger()
router = APIRouter(tags=["system"])


@router.get("/health")
async def health():
    return {"status": "healthy"}


@router.get("/ready")
async def ready(
    invoice_repo: InvoiceRepository = Depends(get_invoice_repo),
    bao: OpenBaoClient = Depends(get_openbao_client)
):
    try:
        # Check DB via repo (simple check)
        await invoice_repo.get_pending_older_than(1, limit=1)

        import redis
        r = redis.from_url(settings.REDIS_URL)
        r.ping()

        bao.client.sys.read_health_status()

        return {"status": "ready"}
    except Exception as exc:
        logger.error(f"Readiness check failed: {exc}")
        raise_problem(503, "not-ready", "Service Unavailable", "Not ready")


@router.get("/metrics")
async def metrics():
    return get_metrics()
