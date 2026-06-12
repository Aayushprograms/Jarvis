from fastapi import APIRouter, Query
import requests

from services.config import settings

router = APIRouter()


@router.get("/weather")
async def weather(lat: float | None = Query(default=None), lon: float | None = Query(default=None)):
    if lat is None or lon is None:
        return {
            "city": settings.weather_city,
            "temperature": None,
            "humidity": None,
            "wind": None,
            "condition": "Location unavailable",
        }

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}"
        f"&longitude={lon}"
        "&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
    )

    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        current = res.json()["current"]
        return {
            "city": "Current Location",
            "temperature": round(current["temperature_2m"], 1),
            "humidity": current["relative_humidity_2m"],
            "wind": round(current["wind_speed_10m"], 1),
            "condition": "Live Weather",
        }
    except Exception as exc:
        return {
            "city": "Offline",
            "temperature": None,
            "humidity": None,
            "wind": None,
            "condition": f"Weather unavailable: {exc}",
        }
