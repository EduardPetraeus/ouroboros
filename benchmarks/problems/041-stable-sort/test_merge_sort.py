from merge_sort import merge_sort


def test_stable_equal_keys():
    """Elements with equal keys must preserve original order."""
    items = [(1, "a"), (2, "b"), (1, "c")]
    result = merge_sort(items)
    assert result == [(1, "a"), (1, "c"), (2, "b")]


def test_stable_all_equal():
    """All keys equal: output order must match input order."""
    items = [(5, "first"), (5, "second"), (5, "third"), (5, "fourth")]
    result = merge_sort(items)
    assert result == [(5, "first"), (5, "second"), (5, "third"), (5, "fourth")]


def test_already_sorted():
    items = [(1, "x"), (2, "y"), (3, "z")]
    result = merge_sort(items)
    assert result == [(1, "x"), (2, "y"), (3, "z")]


def test_reverse_sorted():
    items = [(3, "c"), (2, "b"), (1, "a")]
    result = merge_sort(items)
    assert result == [(1, "a"), (2, "b"), (3, "c")]


def test_stable_interleaved():
    """Multiple groups of equal keys, interleaved."""
    items = [(2, "b1"), (1, "a1"), (2, "b2"), (1, "a2"), (3, "c1")]
    result = merge_sort(items)
    assert result == [(1, "a1"), (1, "a2"), (2, "b1"), (2, "b2"), (3, "c1")]
