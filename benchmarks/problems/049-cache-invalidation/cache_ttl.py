"""LRU cache with time-to-live (TTL) expiration based on last access time."""

from __future__ import annotations

import time
from collections import OrderedDict


class TTLCache:
    """An LRU cache where entries expire after `ttl` seconds since last access.

    Args:
        max_size: Maximum number of entries.
        ttl: Time-to-live in seconds (based on last access, not insertion).
    """

    def __init__(self, max_size: int = 128, ttl: float = 60.0):
        self._max_size = max_size
        self._ttl = ttl
        self._store: OrderedDict[str, tuple] = (
            OrderedDict()
        )  # key -> (value, insert_time, last_access_time)

    def put(self, key: str, value) -> None:
        """Insert or update a cache entry."""
        now = time.monotonic()
        if key in self._store:
            self._store.move_to_end(key)
        self._store[key] = (value, now, now)  # (value, insert_time, last_access_time)

        while len(self._store) > self._max_size:
            self._store.popitem(last=False)

    def get(self, key: str, default=None):
        """Retrieve a value from cache, returning default if missing or expired.

        Should check expiration against last access time, refreshing it on hit.
        """
        if key not in self._store:
            return default

        value, insert_time, last_access_time = self._store[key]
        now = time.monotonic()

        # BUG: checks against insert_time instead of last_access_time
        if now - insert_time > self._ttl:
            del self._store[key]
            return default

        # Update last access time and move to end (most recently used)
        self._store.move_to_end(key)
        self._store[key] = (value, insert_time, now)
        return value

    def __len__(self) -> int:
        return len(self._store)

    def __contains__(self, key: str) -> bool:
        return self.get(key) is not None

    def clear(self) -> None:
        self._store.clear()

    @property
    def keys(self) -> list[str]:
        """Return non-expired keys."""
        now = time.monotonic()
        return [k for k, (_, ins_t, _) in self._store.items() if now - ins_t <= self._ttl]
