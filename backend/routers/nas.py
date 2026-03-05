# Tag: core
# Path: /Users/hodduk/Documents/git/CTRL/backend/routers/nas.py

import httpx
from fastapi import APIRouter, HTTPException, Depends
from config import Settings, get_settings
from cache import cache

router = APIRouter(tags=["nas"])

BASE = "/webapi/entry.cgi"


async def _login(client: httpx.AsyncClient, settings: Settings) -> str:
    """DSM API 로그인 후 sid 반환."""
    resp = await client.get(
        f"http://{settings.dsm_host}:{settings.dsm_port}{BASE}",
        params={
            "api": "SYNO.API.Auth",
            "version": 7,
            "method": "login",
            "account": settings.dsm_username,
            "passwd": settings.dsm_password,
        },
    )
    data = resp.json()
    if not data.get("success"):
        raise HTTPException(status_code=502, detail=f"NAS login failed: {data}")
    return data["data"]["sid"]


async def _api_call(client: httpx.AsyncClient, host: str, port: int, sid: str, api: str, version: int = 1, **extra) -> dict:
    """DSM API 호출 헬퍼."""
    params = {"api": api, "version": version, "method": "get", "_sid": sid, **extra}
    resp = await client.get(f"http://{host}:{port}{BASE}", params=params)
    data = resp.json()
    if not data.get("success"):
        return {}
    return data.get("data", {})


@router.get("/nas/info")
async def nas_info(settings: Settings = Depends(get_settings)):
    """NAS 시스템 정보 (CPU, 메모리, 디스크, 도커)."""
    if not settings.dsm_host:
        raise HTTPException(status_code=503, detail="NAS not configured")

    cached = cache.get("nas:info")
    if cached:
        return cached

    async with httpx.AsyncClient(timeout=10) as client:
        sid = await _login(client, settings)
        host, port = settings.dsm_host, settings.dsm_port

        util = await _api_call(client, host, port, sid, "SYNO.Core.System.Utilization")
        storage = await _api_call(client, host, port, sid, "SYNO.Storage.CGI.Storage", method="load_info")
        docker = await _api_call(client, host, port, sid, "SYNO.Docker.Container", method="list", limit=0, offset=0, type="all")

        # CPU
        cpu = util.get("cpu", {})
        cpu_percent = cpu.get("user_load", 0) + cpu.get("system_load", 0) + cpu.get("other_load", 0)

        # Memory (memory_size is in KB)
        mem = util.get("memory", {})
        mem_total_mb = round(mem.get("memory_size", 0) / 1024)
        mem_percent = mem.get("real_usage", 0)

        # Storage volumes
        volumes = []
        for vol in storage.get("volumes", []):
            total = vol.get("size", {}).get("total", "0")
            used = vol.get("size", {}).get("used", "0")
            total_bytes = int(total)
            used_bytes = int(used)
            total_gb = round(total_bytes / (1024 ** 3), 1) if total_bytes else 0
            used_gb = round(used_bytes / (1024 ** 3), 1) if used_bytes else 0
            pct = round(used_bytes / total_bytes * 100, 1) if total_bytes else 0
            volumes.append({
                "name": vol.get("id", ""),
                "total_gb": total_gb,
                "used_gb": used_gb,
                "percent": pct,
            })

        # Docker containers
        containers = []
        for c in docker.get("containers", []):
            state = c.get("State", {})
            containers.append({
                "name": c.get("name", ""),
                "image": c.get("image", ""),
                "running": state.get("Running", False),
                "status": state.get("Status", "unknown"),
                "started_at": state.get("StartedAt", ""),
            })

        # Logout
        await client.get(
            f"http://{host}:{port}{BASE}",
            params={"api": "SYNO.API.Auth", "version": 7, "method": "logout", "_sid": sid},
        )

    result = {
        "online": True,
        "cpu_percent": cpu_percent,
        "mem_total_mb": mem_total_mb,
        "mem_percent": mem_percent,
        "volumes": volumes,
        "containers": containers,
    }
    cache.set("nas:info", result, settings.cache_ttl_system)
    return result
