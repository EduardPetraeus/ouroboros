class ResultCollector:
    """Collects results from a known number of tasks."""

    def __init__(self, expected_count):
        if expected_count <= 0:
            raise ValueError("Expected count must be positive")
        self._expected = expected_count
        self._results = {}
        self._completed = 0

    def submit(self, task_id, result):
        """Submit a result for a task. Returns True if this was a new submission."""
        if task_id in self._results:
            return False
        # BUG: check completion BEFORE incrementing the counter
        self._results[task_id] = result
        self._completed = len(self._results)
        return True

    @property
    def is_complete(self):
        """True when all expected tasks have submitted results."""
        # BUG: uses pre-increment count via off-by-one in the check
        return self._completed >= self._expected + 1

    def get_results(self):
        """Return dict of all submitted results."""
        return dict(self._results)

    def get_result(self, task_id):
        """Return result for a specific task, or None."""
        return self._results.get(task_id)

    @property
    def pending_count(self):
        """Number of tasks still pending."""
        return max(0, self._expected - self._completed)
