from pricing import calculate_discount, calculate_total


def test_twenty_percent_off():
    assert calculate_discount(100, 20) == 80.0


def test_no_discount():
    assert calculate_discount(50, 0) == 50.0


def test_full_discount():
    assert calculate_discount(100, 100) == 0.0


def test_small_discount():
    assert calculate_discount(200, 10) == 180.0


def test_total():
    items = [(100, 20), (50, 10)]
    assert calculate_total(items) == 125.0  # 80 + 45
