import os
from typing import AsyncGenerator, Any

from redis.asyncio import Redis as AsyncRedis

redis_client = AsyncRedis.from_url(
    os.getenv('REDIS_URL', 'redis://not_found_in_env'),
    decode_responses=True
)


async def get_redis() -> AsyncGenerator[AsyncRedis, Any]:
    try:
        yield redis_client
    finally:
        await redis_client.close()
