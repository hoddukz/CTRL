# Tag: core
# Path: /Users/hodduk/Documents/git/CTRL/backend/routers/system.py

import platform
import psutil
from fastapi import APIRouter

router = APIRouter(tags=["system"])


@router.get("/system/host")
async def host_info():
    """현재 호스트의 CPU, 메모리, 디스크 정보."""
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    # macOS: 실제 데이터는 /System/Volumes/Data에 있음
    import os
    data_vol = "/System/Volumes/Data"
    disk_path = data_vol if os.path.exists(data_vol) else "/"
    disk = psutil.disk_usage(disk_path)

    return {
        "hostname": platform.node(),
        "os": f"{platform.system()} {platform.release()}",
        "cpu_percent": cpu,
        "cpu_cores": psutil.cpu_count(),
        "mem_total_gb": round(mem.total / (1024 ** 3), 1),
        "mem_used_gb": round(mem.used / (1024 ** 3), 1),
        "mem_percent": mem.percent,
        "disk_total_gb": round(disk.total / (1024 ** 3), 1),
        "disk_used_gb": round(disk.used / (1024 ** 3), 1),
        "disk_percent": round(disk.percent, 1),
    }
