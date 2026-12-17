import logging

import redis.asyncio as redis
from fastapi import HTTPException, Request

from app.cache import client
from app.config import RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW_SECONDS

logger = logging.getLogger(__name__)


async def enforce_rate_limit(request: Request) -> None:
    ip_address = request.client.host if request.client else "unknown"
    key = f"rate_limit:{ip_address}"

    try:
        async with client.pipeline() as pipeline:
            pipeline.incr(key)
            pipeline.expire(key, RATE_LIMIT_WINDOW_SECONDS, nx=True)
            request_count, _ = await pipeline.execute()
    except redis.RedisError as error:
        logger.warning("Rate limit dilewati, Redis bermasalah: %s", error)
        return
    logger.info("Rate limit: ip=%s count=%s limit=%s", ip_address, request_count, RATE_LIMIT_REQUESTS)

    if request_count > RATE_LIMIT_REQUESTS:
        raise HTTPException(
            429,
            "Terlalu banyak permintaan, coba lagi nanti",
            headers={"Retry-After": str(RATE_LIMIT_WINDOW_SECONDS)},
        )