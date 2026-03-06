class Debouncer:
    """Debounce wrapper: collapses rapid calls, uses last call's arguments."""

    def __init__(self, func):
        self._func = func
        self._pending_args = None
        self._pending_kwargs = None
        self._call_count = 0
        self._result = None

    def trigger(self, *args, **kwargs):
        """Schedule a debounced call. Resets timer. Stores latest args."""
        self._call_count += 1
        # BUG: only captures args on the first call, ignores later updates
        if self._pending_args is None:
            self._pending_args = args
            self._pending_kwargs = kwargs

    def flush(self):
        """Execute the function with the most recently triggered arguments.

        Returns the result, or None if nothing was pending.
        """
        if self._pending_args is None:
            return None
        result = self._func(*self._pending_args, **self._pending_kwargs)
        self._pending_args = None
        self._pending_kwargs = None
        self._result = result
        return result

    def cancel(self):
        """Cancel any pending debounced call."""
        self._pending_args = None
        self._pending_kwargs = None

    @property
    def pending(self):
        """Whether there is a pending call."""
        return self._pending_args is not None

    @property
    def call_count(self):
        """How many times trigger has been called since last flush."""
        return self._call_count
