from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from src.config import settings
from src.interfaces.http.error_handler import raise_problem
from src.domain.repositories.tenant_repository import TenantRepository
from src.interfaces.http.dependencies import get_tenant_repo
import logging

logger = logging.getLogger(__name__)
security = HTTPBearer()

async def get_current_tenant(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    repo: TenantRepository = Depends(get_tenant_repo)
):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        tenant_id = payload.get("tenant_id")
        if not tenant_id:
            raise_problem(401, "unauthorized", "Unauthorized", "Invalid token")
    except JWTError:
        raise_problem(401, "unauthorized", "Unauthorized", "Invalid or expired token")

    tenant = await repo.get_by_id(tenant_id)
    if not tenant or not tenant.active:
        raise_problem(403, "forbidden", "Forbidden", "Tenant not authorized")
    return tenant

def create_access_token(tenant_id: str, role: str = "tenant") -> str:
    from datetime import datetime, timedelta
    expiry = datetime.utcnow() + timedelta(hours=settings.JWT_EXPIRY_HOURS)
    return jwt.encode(
        {"tenant_id": str(tenant_id), "role": role, "exp": expiry},
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALGORITHM
    )


def require_role(*allowed_roles: str):
    async def role_dependency(
        credentials: HTTPAuthorizationCredentials = Depends(security),
    ):
        try:
            payload = jwt.decode(
                credentials.credentials,
                settings.JWT_SECRET,
                algorithms=[settings.JWT_ALGORITHM],
            )
        except JWTError:
            raise_problem(401, "unauthorized", "Unauthorized", "Invalid or expired token")

        role = payload.get("role")
        if role not in allowed_roles:
            raise_problem(403, "forbidden", "Forbidden", "Insufficient role")
        return payload

    return role_dependency
