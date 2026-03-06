from min_heap import MinHeap


def test_extract_min_sorted_order():
    """Extracting all elements must yield them in ascending order."""
    h = MinHeap()
    for val in [5, 3, 8, 1, 2]:
        h.insert(val)
    result = [h.extract_min() for _ in range(5)]
    assert result == [1, 2, 3, 5, 8]


def test_right_child_smaller():
    """Specifically triggers the bug: right child is smaller than left."""
    h = MinHeap()
    # Insert in an order that places a smaller value as right child
    for val in [10, 20, 5, 30, 15, 3]:
        h.insert(val)
    result = [h.extract_min() for _ in range(6)]
    assert result == [3, 5, 10, 15, 20, 30]


def test_single_element():
    h = MinHeap()
    h.insert(42)
    assert h.extract_min() == 42
    assert len(h) == 0


def test_peek_returns_min():
    h = MinHeap()
    for val in [7, 2, 9]:
        h.insert(val)
    assert h.peek() == 2
    assert len(h) == 3


def test_descending_inserts():
    """Insert in descending order, extract must still be ascending."""
    h = MinHeap()
    for val in [100, 80, 60, 40, 20, 10, 5, 1]:
        h.insert(val)
    result = [h.extract_min() for _ in range(8)]
    assert result == [1, 5, 10, 20, 40, 60, 80, 100]
