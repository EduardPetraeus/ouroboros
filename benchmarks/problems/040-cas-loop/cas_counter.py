class CASCounter:
    """A counter using compare-and-swap semantics.

    Simulates lock-free concurrent access. The compare_and_swap method
    is the atomic primitive; increment should use it in a retry loop.
    """

    def __init__(self, initial=0):
        self._value = initial

    def get(self):
        """Read the current counter value."""
        return self._value

    def compare_and_swap(self, expected, new_value):
        """Atomically set value to new_value if current value equals expected.

        Returns True if swap succeeded, False if value had changed.
        """
        if self._value == expected:
            self._value = new_value
            return True
        return False

    def increment(self, delta=1):
        """Increment counter by delta. Should retry CAS until success.

        Returns the new value after successful increment.
        """
        # BUG: only tries CAS once, returns False on failure instead of retrying
        current = self.get()
        success = self.compare_and_swap(current, current + delta)
        if success:
            return current + delta
        return False

    def decrement(self, delta=1):
        """Decrement counter by delta. Should retry CAS until success."""
        current = self.get()
        success = self.compare_and_swap(current, current - delta)
        if success:
            return current - delta
        return False
