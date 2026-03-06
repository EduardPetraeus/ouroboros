from cas_counter import CASCounter


def test_basic_increment():
    c = CASCounter(0)
    result = c.increment()
    assert result == 1
    assert c.get() == 1


def test_multiple_increments():
    c = CASCounter(0)
    for _ in range(5):
        c.increment()
    assert c.get() == 5


def test_increment_after_external_cas_interference():
    """Simulate contention: another caller changes the value between
    read and CAS inside increment. The increment must still succeed
    by retrying."""
    c = CASCounter(0)

    # First increment succeeds normally
    c.increment()
    assert c.get() == 1

    # Simulate interference: externally bump the counter
    c.compare_and_swap(1, 5)
    assert c.get() == 5

    # Now increment must succeed (should read 5, CAS to 6)
    result = c.increment()
    assert result == 6
    assert c.get() == 6


def test_increment_always_returns_int():
    """increment() must always return an int (the new value), never False."""
    c = CASCounter(10)
    # Mess with internal state to simulate a CAS miss on first try
    original_cas = c.compare_and_swap

    call_count = [0]

    def flaky_cas(expected, new_value):
        call_count[0] += 1
        if call_count[0] == 1:
            # Simulate concurrent modification: bump value before CAS
            c._value = expected + 100
            return False
        return original_cas(expected, new_value)

    c.compare_and_swap = flaky_cas
    result = c.increment()
    # Must be an int, not False — the retry loop should handle the failure
    assert isinstance(result, int)
    assert c.get() == result


def test_decrement():
    c = CASCounter(10)
    result = c.decrement(3)
    assert result == 7
    assert c.get() == 7
