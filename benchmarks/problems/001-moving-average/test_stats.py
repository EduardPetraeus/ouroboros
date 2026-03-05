from stats import moving_average


def test_basic():
    assert moving_average([1, 2, 3, 4, 5], 3) == [2.0, 3.0, 4.0]


def test_window_2():
    assert moving_average([10, 20, 30, 40], 2) == [15.0, 25.0, 35.0]


def test_window_equals_length():
    assert moving_average([1, 2, 3], 3) == [2.0]


def test_too_short():
    assert moving_average([1, 2], 3) == []


def test_single_element_window():
    assert moving_average([5, 10, 15], 1) == [5.0, 10.0, 15.0]
