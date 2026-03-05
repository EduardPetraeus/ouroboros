class EventEmitter:
    """Simple event emitter with on/once/emit support."""

    def __init__(self):
        self._handlers = {}

    def on(self, event, handler):
        """Register a persistent handler for an event."""
        if event not in self._handlers:
            self._handlers[event] = []
        self._handlers[event].append({"fn": handler, "once": False})

    def once(self, event, handler):
        """Register a handler that fires only once."""
        if event not in self._handlers:
            self._handlers[event] = []
        self._handlers[event].append({"fn": handler, "once": True})

    def emit(self, event, *args):
        """Emit an event, calling all registered handlers."""
        if event not in self._handlers:
            return
        for handler in self._handlers[event]:
            handler["fn"](*args)

    def off(self, event, handler):
        """Remove a handler for an event."""
        if event in self._handlers:
            self._handlers[event] = [
                h for h in self._handlers[event] if h["fn"] != handler
            ]
