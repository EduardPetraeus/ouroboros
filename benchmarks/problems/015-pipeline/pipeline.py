class Pipeline:
    """Chainable data processing pipeline."""

    def __init__(self, data):
        self.data = list(data)
        self._filters = []
        self._transforms = []

    def filter(self, fn):
        """Add a filter predicate. Returns pipeline for chaining."""
        p = Pipeline(self.data)
        p._filters.append(fn)
        return p

    def transform(self, fn):
        """Add a transform function. Returns pipeline for chaining."""
        p = Pipeline(self.data)
        p._transforms.append(fn)
        return p

    def execute(self):
        """Execute the pipeline and return results."""
        result = self.data

        # Apply transforms first
        for t in self._transforms:
            result = [t(item) for item in result]

        # Then apply filters
        for f in self._filters:
            result = [item for item in result if f(item)]

        return result
