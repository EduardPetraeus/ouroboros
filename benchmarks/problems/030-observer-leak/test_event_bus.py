import gc


from event_bus import EventBus
from subscriber import Subscriber


def test_basic_publish_subscribe():
    """Subscribers should receive published events."""
    bus = EventBus()
    sub = Subscriber("alice")
    bus.subscribe("user.login", sub.on_event)

    count = bus.publish("user.login", {"user": "alice"})

    assert count == 1
    assert len(sub.received_events) == 1
    assert sub.received_events[0] == ("user.login", {"user": "alice"})


def test_dead_reference_does_not_crash():
    """Publishing after a subscriber is garbage collected should not raise."""
    bus = EventBus()
    sub = Subscriber("temp")
    bus.subscribe("data.update", sub.on_event)

    # Remove the only strong reference and force GC
    del sub
    gc.collect()

    # This should NOT raise — dead refs should be silently skipped
    count = bus.publish("data.update", {"key": "value"})
    assert count == 0


def test_dead_references_are_cleaned_up():
    """After notifying, dead weak references should be removed from the list."""
    bus = EventBus()
    sub1 = Subscriber("keeper")
    sub2 = Subscriber("temporary")
    bus.subscribe("tick", sub1.on_event)
    bus.subscribe("tick", sub2.on_event)

    assert bus.subscriber_count("tick") == 2

    del sub2
    gc.collect()

    # Publish should clean up the dead ref
    bus.publish("tick", {"n": 1})

    assert bus.subscriber_count("tick") == 1
    assert len(sub1.received_events) == 1


def test_multiple_event_types():
    """Subscribers to different event types should be independent."""
    bus = EventBus()
    sub = Subscriber("multi")
    bus.subscribe("event.a", sub.on_event)
    bus.subscribe("event.b", sub.on_event)

    bus.publish("event.a", {"x": 1})
    bus.publish("event.b", {"x": 2})

    assert len(sub.received_events) == 2


def test_unsubscribe_prevents_notification():
    """Unsubscribed callbacks should not receive further events."""
    bus = EventBus()
    sub = Subscriber("unsub")
    bus.subscribe("ping", sub.on_event)

    bus.publish("ping", {"n": 1})
    assert len(sub.received_events) == 1

    bus.unsubscribe("ping", sub.on_event)

    bus.publish("ping", {"n": 2})
    assert len(sub.received_events) == 1  # Still 1, not 2
