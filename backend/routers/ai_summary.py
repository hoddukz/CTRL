# Tag: core
# Path: /Users/hodduk/Documents/git/CTRL/backend/routers/ai_summary.py

from fastapi import APIRouter, HTTPException, Depends
import httpx
from config import Settings, get_settings

router = APIRouter(tags=["ai"])

# Provider 설정: gemini, openai 등 추가 가능
PROVIDERS = {
    "gemini": {
        "url": "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
        "build_request": lambda key, prompt: {
            "url": f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={key}",
            "headers": {"Content-Type": "application/json"},
            "json": {"contents": [{"parts": [{"text": prompt}]}]},
        },
        "parse_response": lambda data: data.get("candidates", [{}])[0]
            .get("content", {}).get("parts", [{}])[0].get("text", ""),
    },
}


def _get_provider(settings: Settings) -> tuple[str, str]:
    """사용 가능한 AI provider와 키를 반환."""
    if settings.gemini_api_key:
        return "gemini", settings.gemini_api_key
    raise HTTPException(status_code=503, detail="No AI provider configured")


@router.post("/ai/weather-summary")
async def weather_summary(
    weather_data: dict,
    settings: Settings = Depends(get_settings),
):
    """날씨 데이터를 기반으로 AI 요약 생성."""
    provider_name, api_key = _get_provider(settings)
    provider = PROVIDERS[provider_name]

    prompt = (
        f"당신은 날씨 요약 어시스턴트입니다. "
        f"아래 날씨 데이터를 보고 한국어로 2~3문장으로 간결하게 요약해주세요. "
        f"외출 시 참고할 팁을 포함해주세요.\n\n"
        f"도시: {weather_data.get('city', '')}\n"
        f"현재 기온: {weather_data.get('temp', '')}°C\n"
        f"체감 온도: {weather_data.get('feels_like', '')}°C\n"
        f"최고/최저: {weather_data.get('temp_max', '')}° / {weather_data.get('temp_min', '')}°\n"
        f"습도: {weather_data.get('humidity', '')}%\n"
        f"풍속: {weather_data.get('wind_speed', '')} m/s\n"
        f"날씨: {weather_data.get('description', '')}\n"
    )

    req = provider["build_request"](api_key, prompt)
    url = req.pop("url")

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(url, **req)

    if resp.status_code != 200:
        raise HTTPException(status_code=502, detail=f"AI provider error: {resp.status_code}")

    summary = provider["parse_response"](resp.json())
    return {"provider": provider_name, "summary": summary}
