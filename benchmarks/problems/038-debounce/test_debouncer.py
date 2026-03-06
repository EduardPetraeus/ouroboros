from debouncer import Debouncer


def test_single_trigger_and_flush():
    d = Debouncer(lambda x: x * 2)
    d.trigger(5)
    assert d.flush() == 10


def test_last_args_win():
    """Multiple triggers — flush should use the LAST call's arguments."""
    d = Debouncer(lambda x: x)
    d.trigger("first")
    d.trigger("second")
    d.trigger("third")
    assert d.flush() == "third"


def test_last_kwargs_win():
    d = Debouncer(lambda name="?": f"hello {name}")
    d.trigger(name="alice")
    d.trigger(name="bob")
    assert d.flush() == "hello bob"


def test_cancel_clears_pending():
    d = Debouncer(lambda: "done")
    d.trigger()
    d.cancel()
    assert d.pending is False
    assert d.flush() is None


def test_flush_when_nothing_pending():
    d = Debouncer(lambda: "x")
    assert d.flush() is None
