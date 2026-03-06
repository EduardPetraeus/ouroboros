from collections import OrderedDict


class LRUCache:
    """Least Recently Used cache with fixed capacity."""

    def __init__(self, capacity):
        self.capacity = capacity
        self.cache = OrderedDict()

    def get(self, key):
        """Get value by key. Returns -1 if not found."""
        if key not in self.cache:
            return -1
        return self.cache[key]

    def put(self, key, value):
        """Insert or update key-value pair. Evicts LRU if at capacity."""
        if key in self.cache:
            del self.cache[key]
        elif len(self.cache) >= self.capacity:
            self.cache.popitem(last=False)
        self.cache[key] = value
