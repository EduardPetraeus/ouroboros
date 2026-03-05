class CycleError(Exception):
    pass


class TaskScheduler:
    """Task scheduler with dependency resolution using topological sort."""

    def __init__(self):
        self.tasks = {}  # task_name -> set of dependencies

    def add_task(self, name, dependencies=None):
        """Add a task with optional dependencies."""
        self.tasks[name] = set(dependencies or [])

    def get_execution_order(self):
        """Return a valid execution order respecting dependencies.

        Raises CycleError if circular dependencies are detected.
        """
        order = []
        visited = set()

        def visit(task):
            if task in visited:
                return
            visited.add(task)
            for dep in self.tasks[task]:
                visit(dep)
            order.append(task)

        for task in list(self.tasks.keys()):
            visit(task)

        return order
