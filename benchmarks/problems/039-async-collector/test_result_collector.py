from result_collector import ResultCollector


def test_not_complete_initially():
    rc = ResultCollector(3)
    assert rc.is_complete is False
    assert rc.pending_count == 3


def test_complete_after_all_submissions():
    rc = ResultCollector(3)
    rc.submit("task-a", 10)
    rc.submit("task-b", 20)
    assert rc.is_complete is False
    rc.submit("task-c", 30)
    assert rc.is_complete is True
    assert rc.pending_count == 0


def test_single_task_collector():
    rc = ResultCollector(1)
    assert rc.is_complete is False
    rc.submit("only", "done")
    assert rc.is_complete is True


def test_duplicate_submission_ignored():
    rc = ResultCollector(2)
    rc.submit("a", 1)
    assert rc.submit("a", 999) is False  # duplicate
    assert rc.get_result("a") == 1  # original value kept
    assert rc.is_complete is False  # still waiting for second task


def test_get_results():
    rc = ResultCollector(2)
    rc.submit("x", "hello")
    rc.submit("y", "world")
    assert rc.get_results() == {"x": "hello", "y": "world"}
