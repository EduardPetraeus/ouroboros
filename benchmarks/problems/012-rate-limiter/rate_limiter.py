import time


class RateLimiter:
    """Sliding window rate limiter."""

    def __init__(self, max_calls, window_seconds):
        self.max_calls = max_calls
        self.window_seconds = window_seconds
        self.calls = []

    def allow(self):
        """Check if a call is allowed. Returns True if under the rate limit."""
        now = time.monotonic()
        if len(self.calls) >= self.max_calls:
            return False
        self.calls.append(now)
        return True

    def remaining(self):
        """Return number of calls remaining in the current window."""
        return max(0, self.max_calls - len(self.calls))
