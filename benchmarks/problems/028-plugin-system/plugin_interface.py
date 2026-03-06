"""Plugin interface: base class and error types for the plugin system."""

from __future__ import annotations


class CircularDependencyError(Exception):
    """Raised when plugins have circular dependencies."""

    def __init__(self, cycle: list[str]):
        self.cycle = cycle
        cycle_str = " -> ".join(cycle)
        super().__init__(f"Circular dependency detected: {cycle_str}")


class PluginLoadError(Exception):
    """Raised when a plugin fails to load."""

    pass


class PluginBase:
    """Base class that all plugins must inherit from."""

    name: str = ""
    version: str = "0.0.0"
    dependencies: list[str] = []

    def __init__(self):
        if not self.name:
            raise PluginLoadError(f"{type(self).__name__} must define a 'name' attribute")

    def initialize(self, context: dict) -> None:
        """Called when the plugin is loaded. Override to set up resources."""
        pass

    def shutdown(self) -> None:
        """Called when the plugin is unloaded. Override to clean up."""
        pass

    def __repr__(self) -> str:
        return f"<Plugin {self.name} v{self.version}>"
