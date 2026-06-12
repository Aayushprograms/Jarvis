import httpx

from services.config import settings


async def get_weather(city: str | None = None) -> dict:
    selected_city = city or settings.weather_city
    if not settings.openweather_api_key:
        return {
            "city": selected_city,
            "temperature": None,
            "humidity": None,
            "wind": None,
            "condition": "Weather API key missing",
        }

    params = {
        "q": selected_city,
        "appid": settings.openweather_api_key,
        "units": "metric",
    }
    async with httpx.AsyncClient(timeout=8) as client:
        response = await client.get("https://api.openweathermap.org/data/2.5/weather", params=params)
        response.raise_for_status()
        data = response.json()

    return {
        "city": data["name"],
        "temperature": round(data["main"]["temp"]),
        "humidity": data["main"]["humidity"],
        "wind": data["wind"]["speed"],
        "condition": data["weather"][0]["description"].title(),
        "icon": data["weather"][0]["icon"],
    }
