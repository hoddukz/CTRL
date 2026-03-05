# Tag: core
# Path: /Users/hodduk/Documents/git/CTRL/backend/main.py

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from config import get_settings
from routers import weather, calendar, ai_summary, system, nas, coinet

settings = get_settings()

app = FastAPI(title=settings.app_name, docs_url="/api/docs", redoc_url=None)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


app.include_router(weather.router, prefix="/api")
app.include_router(calendar.router, prefix="/api")
app.include_router(ai_summary.router, prefix="/api")
app.include_router(system.router, prefix="/api")
app.include_router(nas.router, prefix="/api")
app.include_router(coinet.router, prefix="/api")

# 개발 모드: frontend 정적 파일 서빙 (Docker에서는 nginx가 담당)
_frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(_frontend_dir):
    @app.get("/")
    async def serve_dashboard():
        return FileResponse(os.path.join(_frontend_dir, "dashboard.html"))

    app.mount("/static", StaticFiles(directory=_frontend_dir), name="frontend")
