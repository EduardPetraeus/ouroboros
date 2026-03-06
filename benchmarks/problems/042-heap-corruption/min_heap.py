"""Min-heap implementation with insert and extract_min."""


class MinHeap:
    """A minimum heap backed by a list."""

    def __init__(self):
        self._data = []

    def insert(self, value):
        """Insert a value into the heap."""
        self._data.append(value)
        self._sift_up(len(self._data) - 1)

    def extract_min(self):
        """Remove and return the minimum element."""
        if not self._data:
            raise IndexError("extract_min from empty heap")
        if len(self._data) == 1:
            return self._data.pop()

        minimum = self._data[0]
        self._data[0] = self._data.pop()
        self._sift_down(0)
        return minimum

    def peek(self):
        """Return the minimum element without removing it."""
        if not self._data:
            raise IndexError("peek at empty heap")
        return self._data[0]

    def __len__(self):
        return len(self._data)

    def _sift_up(self, idx):
        """Move element at idx up until heap property is restored."""
        while idx > 0:
            parent = (idx - 1) // 2
            if self._data[idx] < self._data[parent]:
                self._data[idx], self._data[parent] = self._data[parent], self._data[idx]
                idx = parent
            else:
                break

    def _sift_down(self, idx):
        """Move element at idx down until heap property is restored."""
        size = len(self._data)
        while True:
            left = 2 * idx + 1
            right = 2 * idx + 2
            smallest = idx

            if left < size and self._data[left] < self._data[smallest]:
                smallest = left

            # BUG: compares child INDICES (right < smallest) instead of
            # child VALUES (self._data[right] < self._data[smallest]).
            # Since right > left always, this condition is almost never true,
            # so the right child is effectively ignored.
            if right < size and right < smallest:
                smallest = right

            if smallest != idx:
                self._data[idx], self._data[smallest] = self._data[smallest], self._data[idx]
                idx = smallest
            else:
                break
