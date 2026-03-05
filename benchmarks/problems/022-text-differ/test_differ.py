from differ import compute_diff, format_unified


def test_identical():
    diff = compute_diff(["a", "b"], ["a", "b"])
    assert diff == [(" ", "a"), (" ", "b")]


def test_insertion():
    diff = compute_diff(["a", "c"], ["a", "b", "c"])
    tags = [tag for tag, _ in diff]
    lines = [line for _, line in diff]
    assert "+" in tags
    assert "b" in lines
    # 'a' and 'c' should be context, 'b' should be added
    assert diff[0] == (" ", "a")
    assert diff[-1] == (" ", "c")


def test_deletion():
    diff = compute_diff(["a", "b", "c"], ["a", "c"])
    tags = [tag for tag, _ in diff]
    assert "-" in tags
    assert (" ", "a") == diff[0]
    assert (" ", "c") == diff[-1]


def test_replacement():
    diff = compute_diff(["hello"], ["world"])
    tags = [tag for tag, _ in diff]
    assert "-" in tags
    assert "+" in tags


def test_add_at_start():
    diff = compute_diff(["b"], ["a", "b"])
    assert diff[0] == ("+", "a")
    assert diff[1] == (" ", "b")


def test_delete_at_end():
    diff = compute_diff(["a", "b"], ["a"])
    assert diff[0] == (" ", "a")
    assert diff[1] == ("-", "b")


def test_format_unified():
    diff = compute_diff(["a", "b"], ["a", "c"])
    output = format_unified(diff)
    assert "--- a" in output
    assert "+++ b" in output
    assert "@@" in output
