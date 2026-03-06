"""Merge sort implementation for (key, value) tuples — sorts by key."""


def merge_sort(items):
    """Sort a list of (key, value) tuples by key using merge sort.

    The sort must be STABLE: elements with equal keys preserve their
    original relative order.
    """
    if len(items) <= 1:
        return items[:]

    mid = len(items) // 2
    left = merge_sort(items[:mid])
    right = merge_sort(items[mid:])
    return _merge(left, right)


def _merge(left, right):
    """Merge two sorted lists of (key, value) tuples into one sorted list."""
    result = []
    i = j = 0

    while i < len(left) and j < len(right):
        # BUG: strict < means when keys are equal, we take from RIGHT first,
        # which breaks stability (left elements should come first on ties).
        if left[i][0] < right[j][0]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])
    return result
