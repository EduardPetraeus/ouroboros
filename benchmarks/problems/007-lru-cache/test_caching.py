from caching import LRUCache


def test_basic_get_put():
    cache = LRUCache(2)
    cache.put(1, 10)
    cache.put(2, 20)
    assert cache.get(1) == 10
    assert cache.get(2) == 20


def test_eviction():
    cache = LRUCache(2)
    cache.put(1, 10)
    cache.put(2, 20)
    cache.put(3, 30)  # evicts key 1
    assert cache.get(1) == -1
    assert cache.get(3) == 30


def test_access_updates_recency():
    cache = LRUCache(2)
    cache.put(1, 10)
    cache.put(2, 20)
    cache.get(1)       # key 1 is now most recent
    cache.put(3, 30)   # should evict key 2, not key 1
    assert cache.get(1) == 10
    assert cache.get(2) == -1


def test_update_existing():
    cache = LRUCache(2)
    cache.put(1, 10)
    cache.put(2, 20)
    cache.put(1, 100)  # update key 1
    cache.put(3, 30)   # should evict key 2
    assert cache.get(1) == 100
    assert cache.get(2) == -1


def test_not_found():
    cache = LRUCache(1)
    assert cache.get(999) == -1
