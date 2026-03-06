import pytest

from topo_sort import topo_sort


def test_simple_dag():
    graph = {"a": ["b", "c"], "b": ["d"], "c": ["d"], "d": []}
    result = topo_sort(graph)
    assert result.index("a") < result.index("b")
    assert result.index("a") < result.index("c")
    assert result.index("b") < result.index("d")
    assert result.index("c") < result.index("d")


def test_cycle_raises():
    """A cycle must raise ValueError, not return a partial ordering."""
    graph = {"a": ["b"], "b": ["c"], "c": ["a"]}
    with pytest.raises(ValueError):
        topo_sort(graph)


def test_self_loop_raises():
    """A self-loop is a cycle and must raise ValueError."""
    graph = {"a": ["a"]}
    with pytest.raises(ValueError):
        topo_sort(graph)


def test_linear_chain():
    graph = {"a": ["b"], "b": ["c"], "c": ["d"], "d": []}
    result = topo_sort(graph)
    assert result == ["a", "b", "c", "d"]


def test_disconnected_components():
    graph = {"a": [], "b": [], "c": []}
    result = topo_sort(graph)
    assert set(result) == {"a", "b", "c"}
    assert len(result) == 3
