"""Leitura climática do recorte territorial da ARC."""

from datetime import datetime, timedelta, timezone
from threading import Lock

import requests


CITY = "Tianguá - CE"
LATITUDE = -3.7296
LONGITUDE = -40.9920
FORTALEZA_TZ = timezone(timedelta(hours=-3))
SOURCE_URL = "https://open-meteo.com/"
_cache = {}
_cache_lock = Lock()


def _demo_weather(now):
    return {
        "city": CITY,
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "temperature": 29.0,
        "humidity": 72.0,
        "rainfall_mm": 1.2,
        "observed_at": now.isoformat(timespec="minutes"),
        "source": "Dados locais de contingência",
        "source_url": None,
        "demo_mode": True,
    }


def get_weather(timeout=20, cache_seconds=600, force_refresh=False):
    now = datetime.now(FORTALEZA_TZ)

    with _cache_lock:
        if (
            not force_refresh
            and _cache.get("data")
            and now < _cache.get("expires_at", now)
        ):
            return _cache["data"]

    try:
        response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": LATITUDE,
                "longitude": LONGITUDE,
                "current": "temperature_2m,relative_humidity_2m",
                "hourly": "precipitation",
                "past_days": 1,
                "forecast_days": 1,
                "timezone": "America/Fortaleza",
            },
            timeout=timeout,
        )
        response.raise_for_status()
        payload = response.json()
        current = payload["current"]
        current_time = datetime.fromisoformat(current["time"])
        cutoff = current_time - timedelta(hours=24)
        hourly = payload.get("hourly", {})
        rainfall_values = [
            float(value or 0)
            for timestamp, value in zip(
                hourly.get("time", []), hourly.get("precipitation", [])
            )
            if cutoff <= datetime.fromisoformat(timestamp) <= current_time
        ]
        data = {
            "city": CITY,
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "temperature": float(current["temperature_2m"]),
            "humidity": float(current["relative_humidity_2m"]),
            "rainfall_mm": round(sum(rainfall_values), 1),
            "observed_at": current.get("time") or now.isoformat(timespec="minutes"),
            "source": "Open-Meteo",
            "source_url": SOURCE_URL,
            "demo_mode": False,
        }
    except (requests.RequestException, KeyError, TypeError, ValueError) as exc:
        print(f"AVISO CLIMA: {exc}")
        data = _demo_weather(now)

    with _cache_lock:
        _cache["data"] = data
        _cache["expires_at"] = now + timedelta(seconds=cache_seconds)

    return data
