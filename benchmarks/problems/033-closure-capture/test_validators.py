from validators import make_validators, make_labeled_validators, validate_all


def test_each_validator_uses_own_threshold():
    """Validators for [10, 20, 30] should each use their own threshold."""
    vs = make_validators([10, 20, 30])
    assert vs[0](15) is True  # 15 >= 10
    assert vs[1](15) is False  # 15 >= 20
    assert vs[2](15) is False  # 15 >= 30


def test_validate_all_mixed_results():
    """validate_all(25, [10, 20, 30]) should return [True, True, False]."""
    result = validate_all(25, [10, 20, 30])
    assert result == [True, True, False]


def test_first_validator_lowest_threshold():
    """The first validator should use the lowest threshold."""
    vs = make_validators([5, 50, 500])
    assert vs[0](6) is True
    assert vs[1](6) is False


def test_labeled_validators_capture_correctly():
    """Each labeled validator should capture its own label and threshold."""
    pairs = [("low", 10), ("mid", 50), ("high", 90)]
    vs = make_labeled_validators(pairs)
    assert vs[0](30) == ("low", True)
    assert vs[1](30) == ("mid", False)
    assert vs[2](30) == ("high", False)


def test_single_threshold():
    """A single threshold should work correctly."""
    vs = make_validators([42])
    assert vs[0](42) is True
    assert vs[0](41) is False
