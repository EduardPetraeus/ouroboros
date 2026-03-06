import pytest
from scheduler import TaskScheduler, CycleError


def test_no_dependencies():
    s = TaskScheduler()
    s.add_task("a")
    s.add_task("b")
    order = s.get_execution_order()
    assert set(order) == {"a", "b"}


def test_linear_dependencies():
    s = TaskScheduler()
    s.add_task("a")
    s.add_task("b", ["a"])
    s.add_task("c", ["b"])
    order = s.get_execution_order()
    assert order.index("a") < order.index("b") < order.index("c")


def test_diamond_dependencies():
    s = TaskScheduler()
    s.add_task("a")
    s.add_task("b", ["a"])
    s.add_task("c", ["a"])
    s.add_task("d", ["b", "c"])
    order = s.get_execution_order()
    assert order.index("a") < order.index("b")
    assert order.index("a") < order.index("c")
    assert order.index("b") < order.index("d")
    assert order.index("c") < order.index("d")


def test_cycle_detection():
    s = TaskScheduler()
    s.add_task("a", ["b"])
    s.add_task("b", ["a"])
    with pytest.raises(CycleError):
        s.get_execution_order()


def test_self_cycle():
    s = TaskScheduler()
    s.add_task("a", ["a"])
    with pytest.raises(CycleError):
        s.get_execution_order()


def test_missing_dependency():
    s = TaskScheduler()
    s.add_task("a", ["nonexistent"])
    with pytest.raises((KeyError, ValueError)):
        s.get_execution_order()


def test_tasks_added_after_dependents():
    s = TaskScheduler()
    s.add_task("b", ["a"])
    s.add_task("a")  # added after b
    order = s.get_execution_order()
    assert order.index("a") < order.index("b")
