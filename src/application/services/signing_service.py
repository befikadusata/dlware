import hashlib
import json
import logging
from src.domain.repositories.tenant_repository import TenantRepository
from src.infrastructure.openbao_client import OpenBaoClient

logger = logging.getLogger(__name__)
openbao = OpenBaoClient()

def sha512_hash(payload: dict) -> bytes:
    canonical = json.dumps(payload, sort_keys=True, separators=(',', ':'))
    return hashlib.sha512(canonical.encode('utf-8')).digest()

async def sign_payload(tenant_id: str, payload: dict, tenant_repo: TenantRepository) -> dict:
    tenant = await tenant_repo.get_by_id(tenant_id)
    if not tenant:
        raise ValueError(f"Tenant {tenant_id} not found")
    key_alias = tenant.openbao_key_alias

    digest = sha512_hash(payload)
    logger.info(f"Signing payload for tenant {tenant_id}, digest: {digest.hex()[:16]}...")

    signature = openbao.sign_digest(key_alias, digest)
    certificate = openbao.get_certificate(str(tenant_id))

    payload["signature"] = signature
    if certificate:
        payload["certificate"] = certificate

    return payload
