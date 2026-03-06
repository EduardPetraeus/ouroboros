from bounded_buffer import BoundedBuffer


def test_put_and_get_basic():
    buf = BoundedBuffer(3)
    assert buf.put("a") is True
    assert buf.put("b") is True
    assert buf.get() == "a"
    assert buf.get() == "b"


def test_capacity_enforced():
    buf = BoundedBuffer(3)
    assert buf.put(1) is True
    assert buf.put(2) is True
    assert buf.put(3) is True
    # Buffer is at capacity — this must be rejected
    assert buf.put(4) is False
    assert buf.size() == 3


def test_get_from_empty():
    buf = BoundedBuffer(2)
    assert buf.get() is None
    assert buf.is_empty() is True


def test_put_after_get_frees_space():
    buf = BoundedBuffer(2)
    buf.put("x")
    buf.put("y")
    assert buf.is_full() is True
    buf.get()
    assert buf.is_full() is False
    assert buf.put("z") is True
    assert buf.size() == 2


def test_fifo_ordering():
    buf = BoundedBuffer(5)
    for i in range(5):
        buf.put(i)
    results = []
    while not buf.is_empty():
        results.append(buf.get())
    assert results == [0, 1, 2, 3, 4]
