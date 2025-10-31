from redis.asyncio import Redis
from fastapi import Depends

from app.domain.models import Application
from app.infra.redis import get_redis
from app.settings import settings


class ApplicationCache:
    def __init__(self, redis: Redis):
        self.redis = redis

    async def get_application(self, application_id: str) -> Application | None:
        application = await self.redis.get(application_id)
        if application:
            return Application.model_validate_json(application)
        return None

    async def set_application(self, application: Application) -> None:
        await self.redis.set(
            name=application.id,
            value=application.model_dump_json(),
            ex=settings.application_cache_ttl_seconds,
        )


def get_application_cache(redis: Redis = Depends(get_redis)) -> ApplicationCache:
    return ApplicationCache(redis)
