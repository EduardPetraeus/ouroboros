class QueryBuilder:
    """SQL SELECT query builder with method chaining."""

    def __init__(self, table):
        self._table = table
        self._columns = ["*"]
        self._where_clauses = []
        self._where_params = []
        self._order_by = None
        self._limit = None
        self._offset = None

    def select(self, *columns):
        """Specify columns to select."""
        self._columns = list(columns)
        return self

    def where(self, condition, *params):
        """Add a WHERE condition (AND conjunction)."""
        self._where_clauses.append(condition)
        return self

    def order_by(self, column, direction="ASC"):
        """Set ORDER BY clause."""
        self._order_by = f"{column} {direction}"
        return self

    def limit(self, n):
        """Set LIMIT."""
        self._limit = n
        return self

    def offset(self, n):
        """Set OFFSET."""
        self._offset = n
        return self

    def build(self):
        """Build the SQL query string and parameters.

        Returns (sql: str, params: list)
        """
        parts = [f"SELECT {', '.join(self._columns)} FROM {self._table}"]

        if self._order_by:
            parts.append(f"ORDER BY {self._order_by}")

        if self._where_clauses:
            where = " OR ".join(self._where_clauses)
            parts.append(f"WHERE {where}")

        if self._limit is not None:
            parts.append(f"LIMIT {self._limit}")

        return " ".join(parts), self._where_params
