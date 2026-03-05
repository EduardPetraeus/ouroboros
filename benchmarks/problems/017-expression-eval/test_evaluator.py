from evaluator import evaluate


def test_simple_add():
    assert evaluate("2 + 3") == 5.0


def test_precedence():
    assert evaluate("2 + 3 * 4") == 14.0


def test_precedence_complex():
    assert evaluate("10 - 2 * 3 + 4") == 8.0


def test_parentheses():
    assert evaluate("(2 + 3) * 4") == 20.0


def test_division():
    assert evaluate("7 / 2") == 3.5


def test_negative_start():
    assert evaluate("-3 + 5") == 2.0


def test_nested_parens():
    assert evaluate("((2 + 3) * (4 - 1))") == 15.0


def test_mixed():
    assert evaluate("2 * 3 + 4 * 5") == 26.0
