"""Simple regex matcher supporting literal chars, '.', and '*'."""


def match(pattern, text):
    """Return True if pattern matches the ENTIRE text.

    Supports:
      - literal characters (exact match)
      - '.' matches any single character
      - '*' matches zero or more of the preceding element (greedy with backtracking)
    """
    return _match(pattern, 0, text, 0)


def _match(pattern, pi, text, ti):
    """Recursive matcher. pi = pattern index, ti = text index."""
    if pi == len(pattern):
        return ti == len(text)

    # Check if next char in pattern is '*'
    star = pi + 1 < len(pattern) and pattern[pi + 1] == "*"

    if star:
        return _match_star(pattern, pi, text, ti)

    # No star: match single character
    if ti < len(text) and _char_matches(pattern[pi], text[ti]):
        return _match(pattern, pi + 1, text, ti + 1)

    return False


def _char_matches(pat_char, text_char):
    """Check if a single pattern char matches a single text char."""
    if pat_char == ".":
        return True
    return pat_char == text_char


def _match_star(pattern, pi, text, ti):
    """Handle 'X*' where X is pattern[pi]. Greedy but NO backtracking.

    BUG: The greedy approach consumes as many characters as possible,
    then tries to match the rest of the pattern ONCE. If that fails,
    it does NOT try shorter matches (no backtracking). This causes
    patterns like 'a.*b' to fail on 'aXbYb' because '.*' eats 'XbYb'
    and then 'b' has nothing left to match.
    """
    # Greedy: consume as many matching chars as possible
    count = 0
    while ti + count < len(text) and _char_matches(pattern[pi], text[ti + count]):
        count += 1

    # BUG: only tries the fully-greedy option (skip pattern past '*',
    # advance text by full count). Never tries shorter matches.
    return _match(pattern, pi + 2, text, ti + count)
