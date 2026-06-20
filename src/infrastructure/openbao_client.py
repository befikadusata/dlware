from hvac import Client
from hvac.exceptions import InvalidPath
from src.config import settings
import logging

logger = logging.getLogger(__name__)

class OpenBaoClient:
    def __init__(self):
        self.client = Client(
            url=settings.OPENBAO_URL,
            token=settings.OPENBAO_TOKEN
        )
        self.transit_mount = settings.OPENBAO_MOUNT_POINT
        self.kv_mount = "secret"

    def create_tenant_key(self, tenant_id: str) -> str:
        key_alias = f"tenant/{tenant_id}/sign-key"
        try:
            self.client.secrets.transit.create_key(
                name=key_alias,
                mount_point=self.transit_mount,
                type="rsa-2048"
            )
            logger.info(f"Created Transit key for tenant {tenant_id}: {key_alias}")
            return key_alias
        except Exception as e:
            logger.error(f"Failed to create key for tenant {tenant_id}: {e}")
            raise

    def sign_digest(self, key_alias: str, digest: bytes) -> str:
        try:
            response = self.client.secrets.transit.sign_data(
                name=key_alias,
                mount_point=self.transit_mount,
                hash_algorithm="sha2-512",
                digest=digest.hex()
            )
            signature = response["data"]["signature"]
            return signature.split(":")[-1] if ":" in signature else signature
        except Exception as e:
            logger.error(f"Failed to sign digest with key {key_alias}: {e}")
            raise

    def rotate_key(self, key_alias: str):
        try:
            self.client.secrets.transit.rotate_key(
                name=key_alias,
                mount_point=self.transit_mount
            )
            logger.info(f"Rotated key {key_alias}")
        except Exception as e:
            logger.error(f"Failed to rotate key {key_alias}: {e}")
            raise

    def store_certificate(self, tenant_id: str, certificate: str):
        path = f"tenant/{tenant_id}/certificate"
        try:
            self.client.secrets.kv.v2.create_or_update_secret(
                mount_point=self.kv_mount,
                path=path,
                secret={"certificate": certificate}
            )
            logger.info(f"Stored certificate for tenant {tenant_id}")
        except Exception as e:
            logger.error(f"Failed to store certificate for tenant {tenant_id}: {e}")
            raise

    def get_certificate(self, tenant_id: str) -> str:
        path = f"tenant/{tenant_id}/certificate"
        try:
            response = self.client.secrets.kv.v2.read_secret(
                mount_point=self.kv_mount,
                path=path
            )
            return response["data"]["data"]["certificate"]
        except InvalidPath:
            logger.warning(f"No certificate found for tenant {tenant_id}")
            return None
        except Exception as e:
            logger.error(f"Failed to get certificate for tenant {tenant_id}: {e}")
            raise
