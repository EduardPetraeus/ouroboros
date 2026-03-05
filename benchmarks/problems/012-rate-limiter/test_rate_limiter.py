import time
from rate_limiter import RateLimiter


def test_basic_allow():
    rl = RateLimiter(3, 1.0)
    assert rl.allow() is True
    assert rl.allow() is True
    assert rl.allow() is True


def test_exceeds_limit():
    rl = RateLimiter(2, 1.0)
    assert rl.allow() is True
    assert rl.allow() is True
    assert rl.allow() is False


def test_window_expires():
    rl = RateLimiter(2, 0.1)
    assert rl.allow() is True
    assert rl.allow() is True
    assert rl.allow() is False
    time.sleep(0.15)
    assert rl.allow() is True  # window has expired


def test_remaining():
    rl = RateLimiter(3, 1.0)
    assert rl.remaining() == 3
    rl.allow()
    assert rl.remaining() == 2


def test_remaining_after_window():
    rl = RateLimiter(2, 0.1)
    rl.allow()
    rl.allow()
    assert rl.remaining() == 0
    time.sleep(0.15)
    assert rl.remaining() == 2
