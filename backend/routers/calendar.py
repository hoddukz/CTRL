# Tag: core
# Path: /Users/hodduk/Documents/git/CTRL/backend/routers/calendar.py

from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo
import httpx
from icalendar import Calendar
from fastapi import APIRouter, HTTPException, Depends
from config import Settings, get_settings
from cache import cache

router = APIRouter(tags=["calendar"])

KST = ZoneInfo("Asia/Seoul")


def _to_kst(dt_val) -> datetime:
    """date 또는 datetime을 KST datetime으로 변환."""
    if isinstance(dt_val, datetime):
        return dt_val.astimezone(KST)
    if isinstance(dt_val, date):
        return datetime(dt_val.year, dt_val.month, dt_val.day, tzinfo=KST)
    return dt_val


async def _fetch_all_events(settings: Settings) -> tuple[list[dict], list[dict]]:
    """모든 iCal URL에서 이벤트를 가져와 파싱. (events, calendars) 반환."""
    urls = [u.strip() for u in settings.ical_urls.split(",") if u.strip()]
    if not urls:
        raise HTTPException(status_code=503, detail="No iCal URLs configured")

    all_events = []
    calendars = []
    async with httpx.AsyncClient(timeout=30) as client:
        for idx, url in enumerate(urls):
            try:
                resp = await client.get(url)
                if resp.status_code != 200:
                    calendars.append({"id": idx, "name": f"Calendar {idx+1}", "ok": False})
                    continue
                cal = Calendar.from_ical(resp.text)
                cal_name = str(cal.get("x-wr-calname", f"Calendar {idx+1}"))
                calendars.append({"id": idx, "name": cal_name, "ok": True})
                for component in cal.walk():
                    if component.name != "VEVENT":
                        continue
                    dtstart = component.get("dtstart")
                    dtend = component.get("dtend")
                    if not dtstart:
                        continue
                    start = _to_kst(dtstart.dt)
                    end = _to_kst(dtend.dt) if dtend else start
                    summary = str(component.get("summary", ""))
                    location = str(component.get("location", ""))
                    description = str(component.get("description", ""))
                    all_events.append({
                        "title": summary,
                        "start": start.isoformat(),
                        "end": end.isoformat(),
                        "date": start.strftime("%Y-%m-%d"),
                        "location": location,
                        "description": description,
                        "source": idx,
                    })
            except Exception:
                calendars.append({"id": idx, "name": f"Calendar {idx+1}", "ok": False})
                continue

    all_events.sort(key=lambda e: e["start"])
    return all_events, calendars


@router.get("/calendar/events")
async def get_events(
    date: str | None = None,
    month: str | None = None,
    settings: Settings = Depends(get_settings),
):
    """
    일정 조회.
    - date=YYYY-MM-DD: 하루 일정
    - month=YYYY-MM: 월 전체 일정
    - 둘 다 없으면 오늘 기준
    """
    cached = cache.get("calendar:all")
    if cached:
        all_events, calendars = cached
    else:
        all_events, calendars = await _fetch_all_events(settings)
        cache.set("calendar:all", (all_events, calendars), settings.cache_ttl_calendar)

    if month:
        filtered = [e for e in all_events if e["date"].startswith(month)]
        return {"date": month, "events": filtered, "calendars": calendars}

    target = date or datetime.now(KST).strftime("%Y-%m-%d")
    filtered = [e for e in all_events if e["date"] == target]
    return {"date": target, "events": filtered, "calendars": calendars}


@router.post("/calendar/sync")
async def sync_calendar(settings: Settings = Depends(get_settings)):
    """캐시 무시하고 강제 동기화."""
    all_events, calendars = await _fetch_all_events(settings)
    cache.set("calendar:all", (all_events, calendars), settings.cache_ttl_calendar)
    return {"status": "ok", "total_events": len(all_events), "calendars": calendars}
