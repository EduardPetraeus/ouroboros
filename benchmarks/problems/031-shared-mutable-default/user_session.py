class UserSession:
    """Tracks user actions within a session."""

    def __init__(self, user_id, history=[]):
        self.user_id = user_id
        self.history = history

    def record(self, action):
        """Record an action in this session's history."""
        self.history.append(action)
        return self.history

    def last_action(self):
        """Return the most recent action, or None."""
        if self.history:
            return self.history[-1]
        return None

    def action_count(self):
        """Return the number of recorded actions."""
        return len(self.history)

    def clear(self):
        """Clear this session's history."""
        self.history.clear()
