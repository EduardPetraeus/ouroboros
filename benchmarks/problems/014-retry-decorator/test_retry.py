import pytest
from retry import retry


def test_no_retry_needed():
    @retry(max_retries=3)
    def always_works():
        return 42

    assert always_works() == 42


def test_retries_then_succeeds():
    counter = {"n": 0}

    @retry(max_retries=3, exceptions=(ValueError,))
    def fails_twice():
        counter["n"] += 1
        if counter["n"] < 3:
            raise ValueError("not yet")
        return "ok"

    assert fails_twice() == "ok"
    assert counter["n"] == 3


def test_exhausts_retries():
    @retry(max_retries=2, exceptions=(ValueError,))
    def always_fails():
        raise ValueError("fail")

    with pytest.raises(ValueError, match="fail"):
        always_fails()


def test_wrong_exception_not_caught():
    @retry(max_retries=3, exceptions=(ValueError,))
    def raises_type_error():
        raise TypeError("wrong type")

    with pytest.raises(TypeError):
        raises_type_error()


def test_retry_count():
    counter = {"n": 0}

    @retry(max_retries=4, exceptions=(RuntimeError,))
    def count_attempts():
        counter["n"] += 1
        raise RuntimeError("fail")

    with pytest.raises(RuntimeError):
        count_attempts()
    assert counter["n"] == 4
