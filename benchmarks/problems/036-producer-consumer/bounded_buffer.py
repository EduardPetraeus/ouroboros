from collections import deque


class BoundedBuffer:
    """A fixed-capacity buffer for producer-consumer communication."""

    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self.capacity = capacity
        self._buffer = deque()

    def put(self, item):
        """Add an item to the buffer. Returns True if added, False if full."""
        if self.is_full():
            return False
        self._buffer.append(item)
        return True

    def get(self):
        """Remove and return the oldest item. Returns None if empty."""
        if self.is_empty():
            return None
        return self._buffer.popleft()

    def is_full(self):
        """Check if the buffer is at capacity."""
        # BUG: should be >= but uses >, allowing one extra item
        return len(self._buffer) > self.capacity

    def is_empty(self):
        """Check if the buffer has no items."""
        return len(self._buffer) == 0

    def size(self):
        """Return current number of items in the buffer."""
        return len(self._buffer)
