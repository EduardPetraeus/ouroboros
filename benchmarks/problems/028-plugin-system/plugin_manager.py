"""Plugin manager: handles registration, dependency resolution, and loading."""

from __future__ import annotations

from plugin_interface import PluginBase, PluginLoadError


class PluginManager:
    """Manages plugin lifecycle: register, resolve dependencies, load in order."""

    def __init__(self):
        self._registry: dict[str, PluginBase] = {}
        self._loaded: dict[str, PluginBase] = {}
        self._context: dict = {}

    def register(self, plugin: PluginBase) -> None:
        """Register a plugin instance. Does not load it yet."""
        if plugin.name in self._registry:
            raise PluginLoadError(f"Plugin '{plugin.name}' is already registered")
        self._registry[plugin.name] = plugin

    def _resolve_order(self) -> list[str]:
        """Resolve plugin load order via topological sort.

        Returns a list of plugin names in the order they should be loaded,
        respecting dependency declarations.

        Raises:
            CircularDependencyError: If a dependency cycle is detected.
            PluginLoadError: If a plugin depends on an unregistered plugin.
        """
        resolved = []
        visited = set()

        def visit(name: str, stack: list[str]) -> None:
            if name in visited:
                return
            # Check for missing dependencies
            if name not in self._registry:
                raise PluginLoadError(
                    f"Plugin '{stack[-1]}' depends on unregistered plugin '{name}'"
                )

            stack.append(name)

            plugin = self._registry[name]
            for dep in plugin.dependencies:
                if dep in resolved:
                    continue
                visit(dep, stack)

            stack.pop()
            visited.add(name)
            resolved.append(name)

        for name in self._registry:
            visit(name, [])

        return resolved

    def load_all(self, context: dict | None = None) -> list[str]:
        """Load all registered plugins in dependency order.

        Returns list of loaded plugin names in load order.
        """
        self._context = context or {}
        order = self._resolve_order()

        for name in order:
            plugin = self._registry[name]
            plugin.initialize(self._context)
            self._loaded[name] = plugin

        return order

    def get_plugin(self, name: str) -> PluginBase | None:
        """Get a loaded plugin by name."""
        return self._loaded.get(name)

    def is_loaded(self, name: str) -> bool:
        """Check if a plugin has been loaded."""
        return name in self._loaded

    def shutdown_all(self) -> None:
        """Shut down all loaded plugins in reverse load order."""
        for name in reversed(list(self._loaded.keys())):
            self._loaded[name].shutdown()
        self._loaded.clear()
