# Tag: core
# Path: /Users/hodduk/Documents/git/CTRL/backend/routers/coinet.py

import httpx
from fastapi import APIRouter, HTTPException, Depends
from config import Settings, get_settings
from cache import cache

router = APIRouter(tags=["coinet"])


@router.get("/coinet/status")
async def coinet_status(settings: Settings = Depends(get_settings)):
    """Coinet 봇 상태 + 포지션 + 통계 조회."""
    if not settings.coinet_api_url:
        raise HTTPException(status_code=503, detail="Coinet API not configured")

    cached = cache.get("coinet:status")
    if cached:
        return cached

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(f"{settings.coinet_api_url}/api/status")
            if resp.status_code != 200:
                raise HTTPException(status_code=502, detail=f"Coinet API error: {resp.status_code}")
            data = resp.json()
    except httpx.ConnectError:
        raise HTTPException(status_code=502, detail="Coinet API unreachable")

    cache.set("coinet:status", data, 30)
    return data


@router.get("/coinet/history")
async def coinet_history(days: int = 7, settings: Settings = Depends(get_settings)):
    """Coinet 일별 PnL 히스토리."""
    if not settings.coinet_api_url:
        raise HTTPException(status_code=503, detail="Coinet API not configured")

    cache_key = f"coinet:history:{days}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(f"{settings.coinet_api_url}/api/history", params={"days": days})
            if resp.status_code != 200:
                raise HTTPException(status_code=502, detail=f"Coinet API error: {resp.status_code}")
            data = resp.json()
    except httpx.ConnectError:
        raise HTTPException(status_code=502, detail="Coinet API unreachable")

    cache.set(cache_key, data, 60)
    return data
