from btree import BTree


def test_search_after_splits():
    """All inserted keys must be findable after multiple splits."""
    tree = BTree()
    keys = [10, 20, 30, 5, 15]
    for k in keys:
        tree.insert(k)
    for k in keys:
        assert tree.search(k), f"Key {k} not found"


def test_in_order_traversal_sorted():
    """In-order traversal must return keys in sorted order."""
    tree = BTree()
    keys = [10, 20, 30, 5, 15]
    for k in keys:
        tree.insert(k)
    assert tree.get_all_keys() == [5, 10, 15, 20, 30]


def test_search_missing_key():
    tree = BTree()
    for k in [10, 20, 30]:
        tree.insert(k)
    assert not tree.search(25)
    assert not tree.search(0)


def test_many_inserts_sorted():
    """Insert many keys and verify sorted traversal."""
    tree = BTree()
    keys = [50, 25, 75, 10, 30, 60, 80, 5, 15]
    for k in keys:
        tree.insert(k)
    result = tree.get_all_keys()
    assert result == sorted(keys)


def test_split_non_rightmost_child():
    """Trigger a split of a non-rightmost child to expose the append bug."""
    tree = BTree()
    # Insert in order that forces split of left child while right exists
    for k in [20, 40, 10, 30, 5]:
        tree.insert(k)
    assert tree.get_all_keys() == [5, 10, 20, 30, 40]
    for k in [5, 10, 20, 30, 40]:
        assert tree.search(k), f"Key {k} not found"
