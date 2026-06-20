from typing import List
from fastapi import APIRouter, Depends
from src.interfaces.http.auth import require_role
from src.interfaces.http.dependencies import get_tenant_repo, get_onboard_tenant_use_case
from src.domain.repositories.tenant_repository import TenantRepository
from src.application.use_cases.onboard_tenant import OnboardTenantUseCase
from src.models.tenant import TenantOnboardRequest, TenantResponse, TenantSummary

router = APIRouter(prefix="/v1/tenants", tags=["tenants"])


@router.post("/onboard", response_model=TenantResponse)
async def onboard_tenant(
    request: TenantOnboardRequest,
    _: dict = Depends(require_role("admin", "owner")),
    use_case: OnboardTenantUseCase = Depends(get_onboard_tenant_use_case),
):
    try:
        result = await use_case.execute(request.dict())
        return TenantResponse(**result)
    except ValueError as exc:
        from src.error_handler import raise_problem
        raise_problem(409, "tenant-conflict", "Conflict", str(exc))
    except Exception as exc:
        from src.error_handler import raise_problem
        raise_problem(500, "internal-error", "Internal Error", "Tenant onboarding failed")


@router.get("", response_model=List[TenantSummary])
async def list_tenants(
    _: dict = Depends(require_role("admin", "owner", "auditor")),
    repo: TenantRepository = Depends(get_tenant_repo),
):
    tenants = await repo.list_active()
    return [TenantSummary(id=str(t.id), tin=t.tin, legalName=t.legal_name, active=t.active) for t in tenants]


@router.get("/{tenant_id}", response_model=TenantSummary)
async def get_tenant(
    tenant_id: str,
    _: dict = Depends(require_role("admin", "owner", "auditor")),
    repo: TenantRepository = Depends(get_tenant_repo),
):
    from src.error_handler import raise_problem
    
    tenant = await repo.get_by_id(tenant_id)
    if not tenant:
        raise_problem(404, "tenant-not-found", "Not Found", "Tenant not found")

    return TenantSummary(id=str(tenant.id), tin=tenant.tin, legalName=tenant.legal_name, active=tenant.active)
