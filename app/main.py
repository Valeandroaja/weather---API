import logging
from enum import Enum

import uvicorn
from fastapi import Depends, FastAPI
from fastapi.responses import RedirectResponse

from app.cache import get_cached, set_cached
from app.rate_limit import enforce_rate_limit
from app.weather_client import fetch_forecast

HOST = "127.0.0.1"
PORT = 8001


class Period(str, Enum):
    WEEK = "week"
    MONTH = "month"


DATE_RANGES = {Period.WEEK: "next7days", Period.MONTH: "next30days"}
DAY_LIMITS = {Period.WEEK: 7, Period.MONTH: 30}

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="Weather API")


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")


@app.get("/api/v1/weather/{city}", dependencies=[Depends(enforce_rate_limit)])
async def get_weather(city: str, period: Period = Period.WEEK) -> dict:
    cache_key = f"weather:{city.strip().lower()}:{period.value}"

    forecast = await get_cached(cache_key)
    is_cached = forecast is not None

    if not is_cached:
        forecast = await fetch_forecast(city, DATE_RANGES[period])
        await set_cached(cache_key, forecast)

    logger.info("city=%s period=%s cached=%s", city, period.value, is_cached)
    days = forecast["days"][: DAY_LIMITS[period]]
    return {"period": period.value, "cached": is_cached, **forecast, "days": days}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host=HOST, port=PORT, reload=True)