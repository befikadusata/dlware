import redis
import asyncio
import uuid
import logging
from src.config import settings
from datetime import datetime, timedelta
from src.infrastructure.metrics import lock_acquisition_failures_total

logger = logging.getLogger(__name__)

class RedlockService:
    def __init__(self):
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.lock_timeout = 180
        self.renewal_interval = 60

    def _lock_key(self, tenant_id: str) -> str:
        return f"lock:tenant:{tenant_id}"

    async def acquire_lock(self, tenant_id: str, blocking_timeout: int = 5) -> tuple[str, bool]:
        lock_key = self._lock_key(tenant_id)
        lock_value = str(uuid.uuid4())
        end_time = asyncio.get_event_loop().time() + blocking_timeout

        while asyncio.get_event_loop().time() < end_time:
            acquired = self.redis.set(
                lock_key,
                lock_value,
                nx=True,
                ex=self.lock_timeout
            )
            if acquired:
                logger.info(f"Lock acquired for tenant {tenant_id}")
                return lock_value, True
            await asyncio.sleep(0.1)

        logger.warning(f"Failed to acquire lock for tenant {tenant_id}")
        lock_acquisition_failures_total.labels(tenant=tenant_id).inc()
        return lock_value, False

    async def renew_lock(self, tenant_id: str, lock_value: str) -> bool:
        lock_key = self._lock_key(tenant_id)
        current_value = self.redis.get(lock_key)
        if current_value == lock_value:
            self.redis.expire(lock_key, self.lock_timeout)
            return True
        return False

    async def release_lock(self, tenant_id: str, lock_value: str):
        lock_key = self._lock_key(tenant_id)
        current_value = self.redis.get(lock_key)
        if current_value == lock_value:
            self.redis.delete(lock_key)
            logger.info(f"Lock released for tenant {tenant_id}")

    async def with_lock(self, tenant_id: str, func, *args, **kwargs):
        lock_value, acquired = await self.acquire_lock(tenant_id)
        if not acquired:
            raise Exception(f"Could not acquire lock for tenant {tenant_id}")

        renewal_task = None
        try:
            async def _renew_loop():
                while True:
                    await asyncio.sleep(self.renewal_interval)
                    if not await self.renew_lock(tenant_id, lock_value):
                        break

            renewal_task = asyncio.create_task(_renew_loop())
            return await func(*args, **kwargs)
        finally:
            if renewal_task:
                renewal_task.cancel()
            await self.release_lock(tenant_id, lock_value)

lock_service = RedlockService()
