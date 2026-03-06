from events import EventEmitter


def test_on():
    results = []
    ee = EventEmitter()
    ee.on("data", lambda x: results.append(x))
    ee.emit("data", 1)
    ee.emit("data", 2)
    assert results == [1, 2]


def test_once():
    results = []
    ee = EventEmitter()
    ee.once("data", lambda x: results.append(x))
    ee.emit("data", 1)
    ee.emit("data", 2)
    assert results == [1]  # handler should only fire once


def test_mixed_on_and_once():
    persistent = []
    oneshot = []
    ee = EventEmitter()
    ee.on("data", lambda x: persistent.append(x))
    ee.once("data", lambda x: oneshot.append(x))
    ee.emit("data", "a")
    ee.emit("data", "b")
    assert persistent == ["a", "b"]
    assert oneshot == ["a"]


def test_off():
    results = []

    def handler(x):
        results.append(x)

    ee = EventEmitter()
    ee.on("data", handler)
    ee.emit("data", 1)
    ee.off("data", handler)
    ee.emit("data", 2)
    assert results == [1]


def test_no_handlers():
    ee = EventEmitter()
    ee.emit("data", 1)  # should not raise
