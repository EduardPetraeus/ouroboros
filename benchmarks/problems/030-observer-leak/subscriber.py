"""Subscriber: objects that can observe events from the event bus."""

from __future__ import annotations


class Subscriber:
    """A subscriber that receives events and tracks them."""

    def __init__(self, name: str):
        self.name = name
        self.received_events: list[tuple[str, dict]] = []

    def on_event(self, event_type: str, data: dict) -> None:
        """Handle an incoming event."""
        self.received_events.append((event_type, data))

    def clear(self) -> None:
        """Clear received events."""
        self.received_events.clear()

    def __repr__(self) -> str:
        return f"<Subscriber {self.name!r}>"


class FilteredSubscriber(Subscriber):
    """A subscriber that only processes events matching certain types."""

    def __init__(self, name: str, allowed_types: set[str]):
        super().__init__(name)
        self.allowed_types = allowed_types

    def on_event(self, event_type: str, data: dict) -> None:
        """Only record events of allowed types."""
        if event_type in self.allowed_types:
            self.received_events.append((event_type, data))
