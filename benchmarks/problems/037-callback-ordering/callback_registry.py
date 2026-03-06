class CallbackRegistry:
    """Registry that fires callbacks in priority order (lower = higher priority)."""

    def __init__(self):
        # Each event maps to a list of (priority, callback) tuples
        self._callbacks = {}

    def register(self, event, callback, priority=10):
        """Register a callback for an event with a given priority."""
        if event not in self._callbacks:
            self._callbacks[event] = []
        self._callbacks[event].append((priority, callback))

    def unregister(self, event, callback):
        """Remove a specific callback from an event."""
        if event in self._callbacks:
            self._callbacks[event] = [
                (p, cb) for p, cb in self._callbacks[event] if cb is not callback
            ]

    def fire(self, event, *args, **kwargs):
        """Fire all callbacks for an event. Returns list of results.

        Callbacks should be invoked in priority order (lowest number first).
        """
        if event not in self._callbacks:
            return []
        results = []
        # BUG: iterates in registration order, not sorted by priority
        for priority, callback in self._callbacks[event]:
            results.append(callback(*args, **kwargs))
        return results

    def count(self, event):
        """Return number of callbacks registered for an event."""
        return len(self._callbacks.get(event, []))
