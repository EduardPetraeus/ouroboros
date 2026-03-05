from searching import binary_search_first


def test_first_of_duplicates():
    assert binary_search_first([1, 2, 2, 2, 3, 4], 2) == 1


def test_first_of_many():
    assert binary_search_first([1, 1, 1, 1, 1], 1) == 0


def test_single_element():
    assert binary_search_first([5], 5) == 0


def test_not_found():
    assert binary_search_first([1, 2, 3], 4) == -1


def test_first_position():
    assert binary_search_first([3, 3, 3, 5, 7], 3) == 0


def test_no_duplicates():
    assert binary_search_first([1, 3, 5, 7, 9], 5) == 2
