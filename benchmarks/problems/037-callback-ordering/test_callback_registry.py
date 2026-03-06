from callback_registry import CallbackRegistry


def test_single_callback():
    reg = CallbackRegistry()
    reg.register("click", lambda: "clicked")
    assert reg.fire("click") == ["clicked"]


def test_priority_ordering():
    reg = CallbackRegistry()
    order = []
    # Register out of priority order on purpose
    reg.register("save", lambda: order.append("low") or "low", priority=10)
    reg.register("save", lambda: order.append("high") or "high", priority=1)
    reg.register("save", lambda: order.append("mid") or "mid", priority=5)

    results = reg.fire("save")
    assert order == ["high", "mid", "low"]
    assert results == ["high", "mid", "low"]


def test_same_priority_stable():
    reg = CallbackRegistry()
    order = []
    reg.register("evt", lambda: order.append("a") or "a", priority=5)
    reg.register("evt", lambda: order.append("b") or "b", priority=5)
    reg.fire("evt")
    # Same priority: registration order preserved
    assert order == ["a", "b"]


def test_unregister():
    reg = CallbackRegistry()

    def cb():
        return "remove_me"

    reg.register("x", cb, priority=1)
    reg.register("x", lambda: "keep", priority=2)
    reg.unregister("x", cb)
    assert reg.count("x") == 1
    assert reg.fire("x") == ["keep"]


def test_fire_unknown_event():
    reg = CallbackRegistry()
    assert reg.fire("nonexistent") == []
