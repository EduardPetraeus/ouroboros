from graph import shortest_path


def test_simple_path():
    graph = {"A": ["B"], "B": ["A", "C"], "C": ["B"]}
    assert shortest_path(graph, "A", "C") == ["A", "B", "C"]


def test_direct_neighbor():
    graph = {"A": ["B"], "B": ["A"]}
    assert shortest_path(graph, "A", "B") == ["A", "B"]


def test_same_node():
    graph = {"A": ["B"], "B": ["A"]}
    assert shortest_path(graph, "A", "A") == ["A"]


def test_no_path():
    graph = {"A": ["B"], "B": ["A"], "C": []}
    assert shortest_path(graph, "A", "C") == []


def test_multiple_paths():
    graph = {
        "A": ["B", "C"],
        "B": ["A", "D"],
        "C": ["A", "D"],
        "D": ["B", "C"],
    }
    path = shortest_path(graph, "A", "D")
    assert len(path) == 3
    assert path[0] == "A"
    assert path[-1] == "D"
