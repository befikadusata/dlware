import uuid
import structlog
from typing import Dict, Any
from src.domain.entities import Tenant, TenantChain
from src.domain.repositories.tenant_repository import TenantRepository
from src.domain.value_objects.tin import Tin

logger = structlog.get_logger(__name__)

class OnboardTenantUseCase:
    def __init__(
        self,
        tenant_repo: TenantRepository,
        openbao_client: Any  # Should ideally be an interface
    ):
        self.tenant_repo = tenant_repo
        self.openbao_client = openbao_client

    async def execute(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        business = request_data.get("business", {})
        address = request_data.get("address", {})
        source_system = request_data.get("sourceSystem", {})
        eims_creds = request_data.get("eimsCredentials", {})
        cert_info = request_data.get("certificate", {})

        # 1. Validate TIN (Value Object)
        tin_vo = Tin(business.get("tin"))
        
        # 2. Check Uniqueness
        existing = await self.tenant_repo.get_by_tin(str(tin_vo))
        if existing:
            raise ValueError(f"Tenant with TIN {tin_vo} already exists")

        # 3. Infrastructure Side Effect: OpenBao Key Provisioning
        tenant_id = uuid.uuid4()
        key_alias = f"tenant/{tenant_id}/sign-key"
        
        try:
            self.openbao_client.create_tenant_key(str(tenant_id))
            # Also store certificate if provided
            if cert_info.get("data"):
                self.openbao_client.store_certificate(str(tenant_id), cert_info["data"])
        except Exception as exc:
            logger.error("Failed to provision security credentials", error=str(exc))
            raise exc

        # 4. Create Domain Entities
        new_tenant = Tenant(
            id=tenant_id,
            tin=str(tin_vo),
            legal_name=business.get("legalName"),
            vat_number=business.get("vatNumber"),
            region=address.get("region"),
            wereda=address.get("wereda"),
            system_number=source_system.get("systemNumber"),
            system_type=source_system.get("systemType"),
            openbao_key_alias=key_alias,
            eims_client_id=eims_creds.get("clientId"),
            eims_client_secret=eims_creds.get("clientSecret"),
            eims_api_key=eims_creds.get("apiKey"),
            active=True
        )
        
        await self.tenant_repo.save(new_tenant)

        chain = TenantChain(tenant_id=new_tenant.id, doc_number=0)
        await self.tenant_repo.save_chain(chain)

        return {
            "id": str(new_tenant.id),
            "tin": new_tenant.tin,
            "legalName": new_tenant.legal_name,
            "active": new_tenant.active,
            "created_at": new_tenant.created_at.isoformat() if new_tenant.created_at else None
        }
