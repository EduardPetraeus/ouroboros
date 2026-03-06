"""Shared test configuration and custom markers."""

import subprocess


def pytest_configure(config):
    config.addinivalue_line("markers", "docker: requires Docker")
    config.addinivalue_line("markers", "network: requires network access")
    config.addinivalue_line("markers", "slow: slow-running tests")


def docker_available():
    try:
        result = subprocess.run(["docker", "info"], capture_output=True, timeout=5)
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False
