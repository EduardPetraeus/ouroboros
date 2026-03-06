"""Tests for cache_ttl module.

Uses monkeypatching of time.monotonic for deterministic TTL tests.
"""

from cache_ttl import TTLCache
import cache_ttl as cache_module


class FakeClock:
    """Deterministic clock for testing TTL behavior."""

    def __init__(self, start: float = 1000.0):
        self._now = start

    def __call__(self) -> float:
        return self._now

    def advance(self, seconds: float) -> None:
        self._now += seconds


def test_basic_put_get():
    """Basic put and get within TTL should work."""
    cache = TTLCache(max_size=10, ttl=5.0)
    cache.put("a", 42)
    assert cache.get("a") == 42


def test_expired_entry_returns_default():
    """An entry not accessed for longer than TTL should return default."""
    clock = FakeClock()
    original_monotonic = cache_module.time.monotonic
    cache_module.time.monotonic = clock

    try:
        cache = TTLCache(max_size=10, ttl=5.0)
        cache.put("a", 42)
        clock.advance(6.0)  # past TTL
        assert cache.get("a") is None
    finally:
        cache_module.time.monotonic = original_monotonic


def test_access_refreshes_ttl():
    """Accessing an entry should reset the TTL timer.

    If TTL=5s: insert at t=0, read at t=3 (refreshes), read at t=7 should still work
    because only 4 seconds passed since last access.
    """
    clock = FakeClock()
    original_monotonic = cache_module.time.monotonic
    cache_module.time.monotonic = clock

    try:
        cache = TTLCache(max_size=10, ttl=5.0)
        cache.put("key", "value")

        clock.advance(3.0)  # t=3: within TTL, should refresh
        assert cache.get("key") == "value"

        clock.advance(4.0)  # t=7: 4s since last access (t=3), within TTL
        result = cache.get("key")
        assert result == "value", (
            f"Expected 'value' but got {result!r}. "
            "TTL should be based on last access time, not insertion time."
        )
    finally:
        cache_module.time.monotonic = original_monotonic


def test_access_chain_keeps_alive():
    """Repeated accesses should keep the entry alive indefinitely."""
    clock = FakeClock()
    original_monotonic = cache_module.time.monotonic
    cache_module.time.monotonic = clock

    try:
        cache = TTLCache(max_size=10, ttl=5.0)
        cache.put("hot", 999)

        # Access every 2 seconds, 10 times — total 20s but never >5s between accesses
        for _ in range(10):
            clock.advance(2.0)
            assert cache.get("hot") == 999
    finally:
        cache_module.time.monotonic = original_monotonic


def test_lru_eviction():
    """When max_size is reached, oldest entry should be evicted."""
    cache = TTLCache(max_size=2, ttl=60.0)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)  # should evict "a"
    assert cache.get("a") is None
    assert cache.get("b") == 2
    assert cache.get("c") == 3
