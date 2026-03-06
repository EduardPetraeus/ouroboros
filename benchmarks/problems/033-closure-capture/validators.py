def make_validators(thresholds):
    """Create a list of validator functions, one per threshold.

    Each validator returns True if the value meets or exceeds
    its corresponding threshold.
    """
    validators = []
    for threshold in thresholds:

        def check(value):
            return value >= threshold

        validators.append(check)
    return validators


def make_labeled_validators(label_threshold_pairs):
    """Create validators that return (label, passed) tuples.

    Each pair is (label, threshold). The returned functions
    take a value and return (label, bool).
    """
    validators = []
    for label, threshold in label_threshold_pairs:

        def check(value):
            return (label, value >= threshold)

        validators.append(check)
    return validators


def validate_all(value, thresholds):
    """Run all threshold validators and return list of booleans."""
    validators = make_validators(thresholds)
    return [v(value) for v in validators]
