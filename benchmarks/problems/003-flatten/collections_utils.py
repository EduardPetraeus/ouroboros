def flatten(lst):
    """Flatten a nested list into a single flat list."""
    result = []
    for item in lst:
        if isinstance(item, list):
            result.extend(item)
        else:
            result.append(item)
    return result
