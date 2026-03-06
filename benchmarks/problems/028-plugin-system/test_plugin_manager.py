import sys

import pytest

from plugin_interface import CircularDependencyError, PluginBase, PluginLoadError
from plugin_manager import PluginManager


class AuthPlugin(PluginBase):
    name = "auth"
    version = "1.0.0"
    dependencies = []


class DatabasePlugin(PluginBase):
    name = "database"
    version = "1.0.0"
    dependencies = []


class CachePlugin(PluginBase):
    name = "cache"
    version = "1.0.0"
    dependencies = ["database"]


class ApiPlugin(PluginBase):
    name = "api"
    version = "1.0.0"
    dependencies = ["auth", "cache"]


class PluginA(PluginBase):
    name = "plugin_a"
    version = "1.0.0"
    dependencies = ["plugin_b"]


class PluginB(PluginBase):
    name = "plugin_b"
    version = "1.0.0"
    dependencies = ["plugin_a"]


class PluginX(PluginBase):
    name = "plugin_x"
    version = "1.0.0"
    dependencies = ["plugin_y"]


class PluginY(PluginBase):
    name = "plugin_y"
    version = "1.0.0"
    dependencies = ["plugin_z"]


class PluginZ(PluginBase):
    name = "plugin_z"
    version = "1.0.0"
    dependencies = ["plugin_x"]


def test_linear_dependency_order():
    """Plugins should load after their dependencies."""
    mgr = PluginManager()
    mgr.register(CachePlugin())
    mgr.register(DatabasePlugin())

    order = mgr.load_all()
    assert order.index("database") < order.index("cache")


def test_diamond_dependency_order():
    """Complex dependency graphs should resolve correctly."""
    mgr = PluginManager()
    mgr.register(ApiPlugin())
    mgr.register(AuthPlugin())
    mgr.register(CachePlugin())
    mgr.register(DatabasePlugin())

    order = mgr.load_all()
    assert order.index("auth") < order.index("api")
    assert order.index("cache") < order.index("api")
    assert order.index("database") < order.index("cache")


def test_direct_circular_dependency():
    """Two plugins depending on each other should raise CircularDependencyError."""
    mgr = PluginManager()
    mgr.register(PluginA())
    mgr.register(PluginB())

    # Must detect the cycle, not recurse infinitely
    sys.setrecursionlimit(200)
    try:
        with pytest.raises(CircularDependencyError):
            mgr.load_all()
    finally:
        sys.setrecursionlimit(1000)


def test_transitive_circular_dependency():
    """Three plugins forming a cycle (X->Y->Z->X) should raise CircularDependencyError."""
    mgr = PluginManager()
    mgr.register(PluginX())
    mgr.register(PluginY())
    mgr.register(PluginZ())

    sys.setrecursionlimit(200)
    try:
        with pytest.raises(CircularDependencyError):
            mgr.load_all()
    finally:
        sys.setrecursionlimit(1000)


def test_missing_dependency_raises():
    """Depending on an unregistered plugin should raise PluginLoadError."""
    mgr = PluginManager()
    mgr.register(CachePlugin())
    # 'database' is not registered but cache depends on it

    with pytest.raises(PluginLoadError, match="unregistered"):
        mgr.load_all()
