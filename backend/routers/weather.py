# Tag: core
# Path: /Users/hodduk/Documents/git/CTRL/backend/routers/weather.py

from fastapi import APIRouter, HTTPException, Depends
import httpx
from config import Settings, get_settings
from cache import cache

router = APIRouter(tags=["weather"])

OWM_CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
OWM_FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"


@router.get("/weather")
async def get_weather(settings: Settings = Depends(get_settings)):
    if not settings.openweather_api_key:
        raise HTTPException(status_code=503, detail="OpenWeather API key not configured")

    cached = cache.get("weather")
    if cached:
        return cached

    params = {
        "q": f"{settings.openweather_city},{settings.openweather_country}",
        "appid": settings.openweather_api_key,
        "units": settings.openweather_units,
        "lang": settings.openweather_lang,
    }

    async with httpx.AsyncClient(timeout=10) as client:
        current_resp = await client.get(OWM_CURRENT_URL, params=params)
        forecast_resp = await client.get(OWM_FORECAST_URL, params=params)

    if current_resp.status_code != 200:
        raise HTTPException(status_code=502, detail="OpenWeather API error")

    current = current_resp.json()
    forecast_raw = forecast_resp.json() if forecast_resp.status_code == 200 else {}

    # 5일 예보: 하루 1개씩 (12:00 기준) 추출
    daily_forecast = []
    seen_dates = set()
    for item in forecast_raw.get("list", []):
        date = item["dt_txt"].split(" ")[0]
        if date not in seen_dates and "12:00:00" in item["dt_txt"]:
            seen_dates.add(date)
            daily_forecast.append({
                "date": date,
                "temp": round(item["main"]["temp"]),
                "temp_min": round(item["main"]["temp_min"]),
                "temp_max": round(item["main"]["temp_max"]),
                "description": item["weather"][0]["description"],
                "icon": item["weather"][0]["icon"],
            })
            if len(daily_forecast) >= 5:
                break

    result = {
        "current": {
            "temp": round(current["main"]["temp"]),
            "feels_like": round(current["main"]["feels_like"]),
            "temp_min": round(current["main"]["temp_min"]),
            "temp_max": round(current["main"]["temp_max"]),
            "humidity": current["main"]["humidity"],
            "wind_speed": current["wind"]["speed"],
            "description": current["weather"][0]["description"],
            "icon": current["weather"][0]["icon"],
        },
        "city": settings.openweather_city,
        "forecast": daily_forecast,
    }

    cache.set("weather", result, settings.cache_ttl_weather)
    return result
