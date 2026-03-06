"""Tests for the sandbox module."""

import subprocess

import pytest

from ouroboros.engine.sandbox import DockerBackend, TempDirBackend


def test_tempdir_backend_passing():
    backend = TempDirBackend()
    result = backend.run_scoring(
        module_name="example",
        fixed_code="def add(a, b):\n    return a + b\n",
        test_code="from example import add\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    )
    assert result["passed"] is True
    assert result["error"] is None


def test_tempdir_backend_failing():
    backend = TempDirBackend()
    result = backend.run_scoring(
        module_name="example",
        fixed_code="def add(a, b):\n    return a * b\n",
        test_code="from example import add\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    )
    assert result["passed"] is False


def test_tempdir_backend_with_extra_modules():
    backend = TempDirBackend()
    result = backend.run_scoring(
        module_name="calculator",
        fixed_code="from helpers import double\ndef calc(x):\n    return double(x)\n",
        test_code="from calculator import calc\n\ndef test_calc():\n    assert calc(5) == 10\n",
        extra_modules={"helpers": "def double(x):\n    return x * 2\n"},
    )
    assert result["passed"] is True


def test_tempdir_backend_timeout():
    backend = TempDirBackend()
    result = backend.run_scoring(
        module_name="slow",
        fixed_code="import time\ndef slow():\n    time.sleep(100)\n",
        test_code="from slow import slow\n\ndef test_slow():\n    slow()\n",
        timeout=2,
    )
    assert result["passed"] is False
    assert "timed out" in result["error"]


def _docker_available():
    try:
        result = subprocess.run(["docker", "info"], capture_output=True, timeout=5)
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


@pytest.mark.skipif(not _docker_available(), reason="Docker not available")
def test_docker_backend_init():
    backend = DockerBackend()
    assert backend.IMAGE == "ouroboros-scorer:latest"


def test_docker_backend_unavailable(monkeypatch):
    monkeypatch.setattr(DockerBackend, "_docker_available", staticmethod(lambda: False))
    with pytest.raises(RuntimeError, match="Docker not available"):
        DockerBackend()
