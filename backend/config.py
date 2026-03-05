# Tag: core
# Path: /Users/hodduk/Documents/git/CTRL/backend/config.py

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from functools import lru_cache

_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    # Server
    app_name: str = "CTRL Dashboard API"
    debug: bool = False

    # Coinet Bot API
    # iMac Phase 테스트: 8771(p1) 8772(p2) 8773(p3) 8774(p4) 8775(p5)
    # NAS 단일 운용: 8765
    coinet_api_url: str = ""

    # Synology DSM
    dsm_host: str = ""
    dsm_port: int = 5001
    dsm_username: str = ""
    dsm_password: str = ""

    # Docker Engine
    docker_host: str = "unix:///var/run/docker.sock"

    # Home Assistant
    ha_url: str = ""
    ha_token: str = ""

    # OpenWeather
    openweather_api_key: str = ""
    openweather_city: str = "Ansan"
    openweather_country: str = "KR"
    openweather_units: str = "metric"
    openweather_lang: str = "kr"

    # Google Calendar (iCal)
    ical_urls: str = ""

    # Google Gemini
    gemini_api_key: str = ""

    # Cache TTL (seconds)
    cache_ttl_weather: int = 600
    cache_ttl_system: int = 60
    cache_ttl_calendar: int = 300

    model_config = {
        "env_file": str(_ENV_FILE),
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache
def get_settings() -> Settings:
    return Settings()
