"""Event bus: publish-subscribe system with weak references to observers."""

from __future__ import annotations

import weakref


class EventBus:
    """A publish-subscribe event bus that holds weak references to subscribers.

    Uses weakref to avoid preventing garbage collection of subscriber objects.
    When a subscriber is garbage collected, its weak reference becomes dead
    and should be cleaned up on the next notification pass.
    """

    def __init__(self):
        self._subscribers: dict[str, list[weakref.ref]] = {}
        self._history: list[tuple[str, dict]] = []

    def subscribe(self, event_type: str, callback) -> None:
        """Register a callback for an event type using a weak reference.

        The callback should be a bound method or callable object. A weak
        reference is stored so the bus does not prevent garbage collection.
        """
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []

        ref = weakref.ref(callback.__self__)
        self._subscribers[event_type].append((ref, callback.__func__))

    def unsubscribe(self, event_type: str, callback) -> None:
        """Remove a specific callback from an event type."""
        if event_type not in self._subscribers:
            return

        self._subscribers[event_type] = [
            (ref, func)
            for ref, func in self._subscribers[event_type]
            if ref() is not None and ref() is not callback.__self__
        ]

    def publish(self, event_type: str, data: dict | None = None) -> int:
        """Publish an event, notifying all subscribers.

        Returns the number of subscribers that were successfully notified.
        Dead weak references should be skipped and cleaned up.
        """
        data = data or {}
        self._history.append((event_type, data))

        if event_type not in self._subscribers:
            return 0

        notified = 0
        listeners = self._subscribers[event_type]
        for ref, func in listeners:
            obj = ref()
            # Call the method on the referenced object
            func(obj, event_type, data)
            notified += 1

        return notified

    def subscriber_count(self, event_type: str) -> int:
        """Return the number of live subscribers for an event type."""
        if event_type not in self._subscribers:
            return 0
        return sum(1 for ref, _ in self._subscribers[event_type] if ref() is not None)

    def get_history(self) -> list[tuple[str, dict]]:
        """Return the full event history."""
        return list(self._history)
