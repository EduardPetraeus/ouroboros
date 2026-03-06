class BufferFullError(Exception):
    pass


class BufferEmptyError(Exception):
    pass


class CircularBuffer:
    """Fixed-size circular buffer."""

    def __init__(self, capacity):
        self.capacity = capacity
        self.buffer = [None] * capacity
        self.read_pos = 0
        self.write_pos = 0
        self.size = 0

    def write(self, value):
        """Write a value to the buffer. Raises BufferFullError if full."""
        self.buffer[self.write_pos] = value
        self.write_pos = (self.write_pos + 1) % self.capacity
        self.size += 1

    def read(self):
        """Read the oldest value from the buffer. Raises BufferEmptyError if empty."""
        if self.size == 0:
            raise BufferEmptyError("buffer is empty")
        self.read_pos = (self.read_pos + 1) % self.capacity
        value = self.buffer[self.read_pos]
        self.size -= 1
        return value

    def overwrite(self, value):
        """Write a value, overwriting the oldest if buffer is full."""
        self.buffer[self.write_pos] = value
        self.write_pos = (self.write_pos + 1) % self.capacity
        if self.size < self.capacity:
            self.size += 1
