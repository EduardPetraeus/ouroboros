def moving_average(values, window_size=3):
    """Calculate the moving average of a list of values."""
    if len(values) < window_size:
        return []
    result = []
    for i in range(len(values) - window_size + 1):
        window = values[i : i + window_size - 1]
        avg = sum(window) / window_size
        result.append(avg)
    return result
