from fastapi import APIRouter, Depends, Header, Query
from src.interfaces.http.auth import get_current_tenant
from src.domain.entities import Tenant
from src.application.uow.base import UnitOfWork
from src.interfaces.http.dependencies import (
    get_invoice_repo,
    get_idempotency_service,
    get_uow
)
from src.domain.repositories.invoice_repository import InvoiceRepository
from src.application.use_cases.register_invoice import RegisterInvoiceUseCase
from src.application.services.idempotency_service import IdempotencyService
from src.models.invoice import (
    InvoiceListResponse,
    InvoiceRequest,
    InvoiceResponse,
    InvoiceSearchResponse,
    InvoiceStatus,
    InvoiceSummary,
)
from src.infrastructure.rate_limiter import rate_limiter

router = APIRouter(prefix="/v1/invoices", tags=["invoices"])
@router.post("", response_model=InvoiceResponse)
async def create_invoice(
    invoice: InvoiceRequest,
    idempotency_key: str = Header(..., alias="Idempotency-Key", max_length=64),
    tenant: Tenant = Depends(get_current_tenant),
    idempotency: IdempotencyService = Depends(get_idempotency_service),
    uow: UnitOfWork = Depends(get_uow),
):
    await rate_limiter.check_rate_limit(None, str(tenant.id))

    # Dependency injection for UoW
    use_case = RegisterInvoiceUseCase(uow)

    cached = await idempotency.check(idempotency_key, str(tenant.id))
    if cached:
        return InvoiceResponse(success=True, data=cached)

    result = await use_case.execute(str(tenant.id), idempotency_key, invoice.dict())

    await idempotency.save(idempotency_key, str(tenant.id), result)

    return InvoiceResponse(success=True, data=result)


@router.get("", response_model=InvoiceListResponse)
async def list_invoices(
    tenant: Tenant = Depends(get_current_tenant),
    status: InvoiceStatus | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=50, ge=1, le=200),
    repo: InvoiceRepository = Depends(get_invoice_repo),
):
    invoices = await repo.list_by_tenant(str(tenant.id), status, page, limit)
    total = await repo.count_by_tenant(str(tenant.id))

    return InvoiceListResponse(
        invoices=[
            InvoiceSummary(
                id=str(i.id),
                docNumber=i.doc_number,
                status=i.status,
                irn=i.irn,
                created_at=i.created_at.isoformat(),
            )
            for i in invoices
        ],
        total=total,
        page=page,
        limit=limit,
        hasNext=(page * limit) < total,
    )


@router.get("/search", response_model=InvoiceSearchResponse)
async def search_invoices(
    irn: str | None = Query(default=None),
    docNumber: int | None = Query(default=None, ge=1),
    tenant: Tenant = Depends(get_current_tenant),
    repo: InvoiceRepository = Depends(get_invoice_repo),
):
    from src.error_handler import raise_problem
    
    if not irn and not docNumber:
        raise_problem(400, "validation", "Validation Error", "Either irn or docNumber must be provided")

    invoice = None
    if irn:
        invoice = await repo.get_by_irn(str(tenant.id), irn)
    elif docNumber:
        invoice = await repo.get_by_doc_number(str(tenant.id), docNumber)

    if not invoice:
        raise_problem(404, "invoice-not-found", "Not Found", "Invoice not found")

    return InvoiceSearchResponse(
        irn=invoice.irn,
        status=invoice.status,
        docNumber=invoice.doc_number,
        registered_at=invoice.registered_at.isoformat() if invoice.registered_at else None,
    )


@router.get("/{invoice_id}", response_model=InvoiceSummary)
async def get_invoice(
    invoice_id: str,
    tenant: Tenant = Depends(get_current_tenant),
    repo: InvoiceRepository = Depends(get_invoice_repo),
):
    from src.error_handler import raise_problem
    
    invoice = await repo.get_by_id(invoice_id)
    if not invoice or invoice.tenant_id != tenant.id:
        raise_problem(404, "invoice-not-found", "Not Found", "Invoice not found")

    return InvoiceSummary(
        id=str(invoice.id),
        docNumber=invoice.doc_number,
        status=invoice.status,
        irn=invoice.irn,
        created_at=invoice.created_at.isoformat(),
    )
