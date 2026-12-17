import json
import logging

import redis.asyncio as redis

from app.config import CACHE_TTL_SECONDS, REDIS_URL

logger = logging.getLogger(__name__)

client = redis.from_url(
    REDIS_URL, decode_responses=True, socket_connect_timeout=2, socket_timeout=2
)


async def get_cached(key: str) -> dict | None:
    try:
        value = await client.get(key)
    except redis.RedisError as error:
        logger.warning("Gagal membaca cache: %s", error)
        return None
    return json.loads(value) if value else None


async def set_cached(key: str, data: dict) -> None:
    try:
        await client.set(key, json.dumps(data), ex=CACHE_TTL_SECONDS)
    except redis.RedisError as error:
        logger.warning("Gagal menyimpan cache: %s", error)