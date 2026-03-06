import pytest
from pool import ConnectionPool, PoolExhaustedError


def test_acquire_and_release():
    pool = ConnectionPool(max_size=2)
    conn = pool.acquire()
    assert conn is not None
    assert pool.size == 1
    pool.release(conn)
    assert len(pool.available) == 1
    assert len(pool.in_use) == 0


def test_reuses_connections():
    pool = ConnectionPool(max_size=2)
    c1 = pool.acquire()
    pool.release(c1)
    c2 = pool.acquire()
    assert c1.id == c2.id


def test_max_size_enforced():
    pool = ConnectionPool(max_size=2)
    pool.acquire()
    pool.acquire()
    with pytest.raises(PoolExhaustedError):
        pool.acquire()


def test_release_unknown_connection():
    pool = ConnectionPool(max_size=2)
    from pool import Connection

    unknown = Connection()
    with pytest.raises(ValueError):
        pool.release(unknown)


def test_context_manager():
    pool = ConnectionPool(max_size=2)
    with pool as conn:
        assert conn is not None
        assert len(pool.in_use) == 1
    assert len(pool.in_use) == 0
    assert len(pool.available) == 1


def test_context_manager_reuse():
    pool = ConnectionPool(max_size=1)
    with pool as c1:
        pass
    with pool as c2:
        pass
    assert c1.id == c2.id
