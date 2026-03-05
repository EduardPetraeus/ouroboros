from collections_utils import flatten


def test_flat_list():
    assert flatten([1, 2, 3]) == [1, 2, 3]


def test_one_level():
    assert flatten([1, [2, 3], 4]) == [1, 2, 3, 4]


def test_deep_nesting():
    assert flatten([1, [2, [3, 4]], 5]) == [1, 2, 3, 4, 5]


def test_very_deep():
    assert flatten([[[1]], [[2]], [[3]]]) == [1, 2, 3]


def test_empty():
    assert flatten([]) == []


def test_mixed():
    assert flatten([1, [], [2, [3, [4, [5]]]]]) == [1, 2, 3, 4, 5]
