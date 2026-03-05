def lcs_table(a, b):
    """Build LCS length table for two sequences."""
    m, n = len(a), len(b)
    table = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                table[i][j] = table[i - 1][j - 1] + 1
            else:
                table[i][j] = max(table[i - 1][j], table[i][j - 1])
    return table


def compute_diff(old_lines, new_lines):
    """Compute line-by-line diff using LCS.

    Returns list of (tag, line) where tag is ' ', '+', or '-'.
    """
    table = lcs_table(old_lines, new_lines)
    result = []
    i, j = len(old_lines), len(new_lines)

    while i > 0 and j > 0:
        if old_lines[i - 1] == new_lines[j - 1]:
            result.append((" ", old_lines[i - 1]))
            i -= 1
            j -= 1
        elif table[i - 1][j] >= table[i][j - 1]:
            result.append(("-", old_lines[i - 1]))
            i -= 1
        else:
            result.append(("+", new_lines[j - 1]))
            j -= 1

    while i > 0:
        result.append(("-", old_lines[i - 1]))
        i -= 1

    while j > 0:
        result.append(("+", new_lines[j - 1]))
        j -= 1

    return result  # Bug: not reversed


def format_unified(diff_lines, old_name="a", new_name="b"):
    """Format diff in unified diff style."""
    adds = sum(1 for tag, _ in diff_lines if tag == "+")
    dels = sum(1 for tag, _ in diff_lines if tag == "-")
    ctx = sum(1 for tag, _ in diff_lines if tag == " ")

    lines = [
        f"--- {old_name}",
        f"+++ {new_name}",
        f"@@ -{1},{dels + ctx} +{1},{adds + ctx} @@",
    ]

    for tag, line in diff_lines:
        lines.append(f"{tag}{line}")

    return "\n".join(lines)
