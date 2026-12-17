import os

from dotenv import load_dotenv

load_dotenv()

BASE_URL = (
    "https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline"
)
REQUEST_TIMEOUT_SECONDS = 10
API_KEY = os.getenv("VISUAL_CROSSING_API_KEY")

if not API_KEY:
    raise RuntimeError("VISUAL_CROSSING_API_KEY belum diisi di file .env")

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "604800"))

RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "30"))
RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))