import pytest
from circular_buffer import CircularBuffer, BufferFullError, BufferEmptyError


def test_read_empty():
    buf = CircularBuffer(3)
    with pytest.raises(BufferEmptyError):
        buf.read()


def test_write_and_read():
    buf = CircularBuffer(3)
    buf.write(1)
    buf.write(2)
    assert buf.read() == 1
    assert buf.read() == 2


def test_write_full_raises():
    buf = CircularBuffer(2)
    buf.write(1)
    buf.write(2)
    with pytest.raises(BufferFullError):
        buf.write(3)


def test_read_order():
    buf = CircularBuffer(5)
    for i in range(5):
        buf.write(i)
    for i in range(5):
        assert buf.read() == i


def test_overwrite_when_full():
    buf = CircularBuffer(3)
    buf.write(1)
    buf.write(2)
    buf.write(3)
    buf.overwrite(4)  # overwrites 1
    assert buf.read() == 2
    assert buf.read() == 3
    assert buf.read() == 4


def test_interleaved_read_write():
    buf = CircularBuffer(3)
    buf.write(10)
    buf.write(20)
    assert buf.read() == 10
    buf.write(30)
    buf.write(40)
    assert buf.read() == 20
    assert buf.read() == 30
    assert buf.read() == 40


def test_overwrite_then_read_all():
    buf = CircularBuffer(2)
    buf.write(1)
    buf.write(2)
    buf.overwrite(3)
    buf.overwrite(4)
    assert buf.read() == 3
    assert buf.read() == 4
