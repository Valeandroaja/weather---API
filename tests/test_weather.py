from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.rate_limit import enforce_rate_limit

URL = "/api/v1/weather/Jakarta"
FAKE_FORECAST = {
    "location": "Jakarta",
    "fetched_at": "2026-01-01T00:00:00+00:00",
    "days": [{"date": f"2026-01-0{number}"} for number in range(1, 9)],
}


@pytest.fixture
def client():
    app.dependency_overrides[enforce_rate_limit] = lambda: None
    yield TestClient(app)
    app.dependency_overrides.clear()


def mock_services(monkeypatch, cached: dict | None) -> AsyncMock:
    fetch = AsyncMock(return_value=FAKE_FORECAST)
    monkeypatch.setattr("app.main.get_cached", AsyncMock(return_value=cached))
    monkeypatch.setattr("app.main.set_cached", AsyncMock())
    monkeypatch.setattr("app.main.fetch_forecast", fetch)
    return fetch


def test_cache_miss_fetches_and_returns_seven_days(client, monkeypatch):
    fetch = mock_services(monkeypatch, cached=None)

    body = client.get(URL).json()

    assert body["cached"] is False
    assert len(body["days"]) == 7
    fetch.assert_awaited_once()


def test_cache_hit_skips_third_party(client, monkeypatch):
    fetch = mock_services(monkeypatch, cached=FAKE_FORECAST)

    body = client.get(URL).json()

    assert body["cached"] is True
    fetch.assert_not_awaited()


def test_invalid_period_is_rejected(client):
    response = client.get(URL, params={"period": "year"})

    assert response.status_code == 422