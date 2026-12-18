# Weather API

REST API cuaca dengan FastAPI, mengambil data dari Visual Crossing,
dilengkapi cache Redis dan rate limiting.

url project from roadmap.sh = https://roadmap.sh/projects/weather-api-wrapper-service

## Fitur
- Prakiraan 7 atau 30 hari berdasarkan nama kota
- Cache Redis (TTL dapat diatur)
- Rate limiting per IP
- Tes otomatis dengan pytest

## Menjalankan (Windows PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env   # lalu isi API key
docker run -d --name weather-redis -p 127.0.0.1:6379:6379 redis:8-alpine
python -m app.main
```

Dokumentasi interaktif: http://127.0.0.1:8001/docs

## Endpoint

`GET /api/v1/weather/{city}?period=week|month`

## Tes

```powershell
python -m pytest -v
```

## Keterbatasan
- Prakiraan jarak jauh kurang akurat
- Data cache bisa berumur sampai 7 hari, lihat `fetched_at`
