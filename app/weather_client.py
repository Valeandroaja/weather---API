import logging
from datetime import datetime, timezone
from urllib.parse import quote

import httpx
from fastapi import HTTPException

from app.config import API_KEY, BASE_URL, REQUEST_TIMEOUT_SECONDS

logger = logging.getLogger(__name__)

# httpx mencatat URL lengkap (termasuk API key) pada level INFO
logging.getLogger("httpx").setLevel(logging.WARNING)


async def fetch_forecast(city: str, date_range: str) -> dict:
    url = f"{BASE_URL}/{quote(city, safe='')}/{date_range}"
    params = {"key": API_KEY, "unitGroup": "metric", "include": "days", "contentType": "json"}

    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
            response = await client.get(url, params=params)
    except httpx.RequestError as error:
        logger.error("Gagal menghubungi Visual Crossing: %s", type(error).__name__)
        raise HTTPException(503, "Layanan cuaca tidak dapat dihubungi") from error

    if response.status_code == 400:
        raise HTTPException(400, "Permintaan ditolak, periksa nama kota")
    if response.status_code == 429:
        raise HTTPException(429, "Kuota layanan cuaca habis, coba lagi nanti")
    if response.status_code != 200:
        logger.error("Visual Crossing membalas status %s", response.status_code)
        raise HTTPException(502, "Layanan cuaca sedang bermasalah")

    return format_forecast(response.json())


def format_forecast(payload: dict) -> dict:
    """Ambil hanya field yang dibutuhkan client."""
    return {
        "location": payload["resolvedAddress"],
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "days": [
            {
                "date": day["datetime"],
                "temp_c": day.get("temp"),
                "temp_min_c": day.get("tempmin"),
                "temp_max_c": day.get("tempmax"),
                "humidity": day.get("humidity"),
                "rain_chance": day.get("precipprob"),
                "conditions": day.get("conditions"),
            }
            for day in payload["days"]
        ],
    }