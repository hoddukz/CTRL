# Tag: util
# Path: /Users/hodduk/Documents/git/CTRL/backend/cache.py

import time
from typing import Any


class SimpleCache:
    """TTL 기반 인메모리 캐시. 외부 의존성 없이 간단하게 사용."""

    def __init__(self):
        self._store: dict[str, tuple[float, Any]] = {}

    def get(self, key: str) -> Any | None:
        if key in self._store:
            expire_at, value = self._store[key]
            if time.time() < expire_at:
                return value
            del self._store[key]
        return None

    def set(self, key: str, value: Any, ttl: int):
        self._store[key] = (time.time() + ttl, value)


cache = SimpleCache()
