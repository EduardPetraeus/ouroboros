class PoolExhaustedError(Exception):
    pass


class Connection:
    """Simulated connection object."""

    _counter = 0

    def __init__(self):
        Connection._counter += 1
        self.id = Connection._counter
        self.closed = False

    def close(self):
        self.closed = True

    def __repr__(self):
        return f"Connection({self.id})"


class ConnectionPool:
    """Connection pool with max size limit."""

    def __init__(self, max_size=5):
        self.max_size = max_size
        self.available = []
        self.in_use = []

    def acquire(self):
        """Get a connection from the pool."""
        if self.available:
            conn = self.available.pop()
            self.in_use.append(conn)
            return conn

        conn = Connection()
        self.in_use.append(conn)
        return conn

    def release(self, conn):
        """Return a connection to the pool."""
        self.in_use.remove(conn)
        self.available.append(conn)

    def __enter__(self):
        return self.acquire()

    def __exit__(self, *args):
        pass  # Bug: doesn't release the connection

    @property
    def size(self):
        """Total connections (available + in_use)."""
        return len(self.available) + len(self.in_use)
