from strings import is_palindrome


def test_simple_palindrome():
    assert is_palindrome("racecar") is True


def test_even_palindrome():
    assert is_palindrome("abba") is True


def test_not_palindrome():
    assert is_palindrome("hello") is False


def test_single_char():
    assert is_palindrome("a") is True


def test_empty():
    assert is_palindrome("") is True


def test_case_insensitive():
    assert is_palindrome("Racecar") is True
