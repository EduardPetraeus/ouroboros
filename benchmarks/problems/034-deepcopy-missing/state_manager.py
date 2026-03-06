class StateManager:
    """Manages application state with snapshot capability."""

    def __init__(self):
        self.state = {}
        self._snapshots = {}

    def set(self, key, value):
        """Set a state value."""
        self.state[key] = value

    def get(self, key, default=None):
        """Get a state value."""
        return self.state.get(key, default)

    def save_snapshot(self, name):
        """Save a named snapshot of the current state."""
        self._snapshots[name] = self.state

    def restore_snapshot(self, name):
        """Restore state from a named snapshot."""
        if name not in self._snapshots:
            raise KeyError(f"No snapshot named '{name}'")
        self.state = self._snapshots[name]

    def get_snapshot(self, name):
        """Return the state dict from a named snapshot."""
        if name not in self._snapshots:
            raise KeyError(f"No snapshot named '{name}'")
        return self._snapshots[name]

    def list_snapshots(self):
        """Return list of snapshot names."""
        return list(self._snapshots.keys())
