from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from src.infrastructure.database import get_db
from src.infrastructure.repositories.sqlalchemy_invoice_repository import SqlAlchemyInvoiceRepository
from src.infrastructure.repositories.sqlalchemy_tenant_repository import SqlAlchemyTenantRepository
from src.infrastructure.repositories.sqlalchemy_idempotency_repository import SqlAlchemyIdempotencyRepository
from src.infrastructure.openbao_client import OpenBaoClient
from src.infrastructure.eims_client import EIMSClient
from src.application.use_cases.register_invoice import RegisterInvoiceUseCase
from src.application.use_cases.onboard_tenant import OnboardTenantUseCase
from src.application.services.idempotency_service import IdempotencyService
from src.application.services.sync_service import SyncService
from src.application.services.token_service import TokenService
from src.infrastructure.unit_of_work.sqlalchemy_uow import SqlAlchemyUnitOfWork
from src.application.uow.base import UnitOfWork

async def get_uow() -> UnitOfWork:
    return SqlAlchemyUnitOfWork()

async def get_invoice_repo(db: AsyncSession = Depends(get_db)):
    return SqlAlchemyInvoiceRepository(db)

async def get_tenant_repo(db: AsyncSession = Depends(get_db)):
    return SqlAlchemyTenantRepository(db)

async def get_idempotency_repo(db: AsyncSession = Depends(get_db)):
    return SqlAlchemyIdempotencyRepository(db)

async def get_idempotency_service(repo = Depends(get_idempotency_repo)):
    return IdempotencyService(repo)

async def get_openbao_client():
    return OpenBaoClient()

async def get_eims_client():
    return EIMSClient()

async def get_sync_service(
    invoice_repo = Depends(get_invoice_repo),
    eims_client = Depends(get_eims_client)
):
    return SyncService(invoice_repo, eims_client)

async def get_token_service(
    tenant_repo = Depends(get_tenant_repo)
):
    return TokenService(tenant_repo)

async def get_register_invoice_use_case(
    invoice_repo = Depends(get_invoice_repo),
    tenant_repo = Depends(get_tenant_repo)
):
    return RegisterInvoiceUseCase(invoice_repo, tenant_repo)

async def get_onboard_tenant_use_case(
    tenant_repo = Depends(get_tenant_repo),
    openbao_client = Depends(get_openbao_client)
):
    return OnboardTenantUseCase(tenant_repo, openbao_client)
