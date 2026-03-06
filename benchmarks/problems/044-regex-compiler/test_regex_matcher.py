from regex_matcher import match


def test_greedy_star_with_backtracking():
    """'.*' must backtrack to allow trailing literal to match."""
    assert match("a.*b", "aXbYb") is True


def test_star_zero_occurrences():
    """'a*' matching zero 'a's at the start."""
    assert match("a*b", "b") is True


def test_dot_star_greedy():
    """'.*' should match everything when nothing follows."""
    assert match(".*", "anything goes") is True


def test_literal_match():
    assert match("abc", "abc") is True
    assert match("abc", "abd") is False


def test_star_backtrack_middle():
    """Star in the middle must backtrack to let rest of pattern match."""
    assert match("a.*c.*e", "abcde") is True
