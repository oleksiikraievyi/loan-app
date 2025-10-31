from redis.asyncio import Redis

# using redis-py instead of aioredis since aioredis is deprecated
# and not recommended + there's an existing issue that it doesn't work 
# with python 3.11+ https://github.com/aio-libs-abandoned/aioredis-py/issues/1409

from app.settings import settings

redis: Redis = None


def get_redis():
    return redis


def init_redis():
    global redis

    # keeping config simple, ideally retries and timeouts
    # should be added
    redis = Redis(
        host=settings.redis_host,
        db=settings.redis_db,
        port=settings.redis_port,
        decode_responses=True,
    )
