import redis
import time
from fastapi import Request, HTTPException
from src.config import settings

class RateLimiter:
    def __init__(self):
        self.redis = redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.per_tenant_limit = 100
        self.global_limit = 10000
        self.window_seconds = 60

    async def check_rate_limit(self, request: Request, tenant_id: str = None):
        now = int(time.time())
        window_key = f"rate_limit:{now // self.window_seconds}"
        
        if tenant_id:
            tenant_key = f"{window_key}:tenant:{tenant_id}"
            count = self.redis.incr(tenant_key)
            self.redis.expire(tenant_key, self.window_seconds)
            if count > self.per_tenant_limit:
                raise HTTPException(
                    status_code=429,
                    detail="Rate limit exceeded",
                    headers={"Retry-After": str(self.window_seconds - (now % self.window_seconds))}
                )
        
        global_key = f"{window_key}:global"
        count = self.redis.incr(global_key)
        self.redis.expire(global_key, self.window_seconds)
        if count > self.global_limit:
            raise HTTPException(
                status_code=429,
                detail="Global rate limit exceeded",
                headers={"Retry-After": str(self.window_seconds - (now % self.window_seconds))}
            )

rate_limiter = RateLimiter()
