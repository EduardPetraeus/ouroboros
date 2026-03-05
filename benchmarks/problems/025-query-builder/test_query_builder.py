from query_builder import QueryBuilder


def test_simple_select():
    sql, params = QueryBuilder("users").build()
    assert sql == "SELECT * FROM users"
    assert params == []


def test_select_columns():
    sql, _ = QueryBuilder("users").select("name", "email").build()
    assert sql == "SELECT name, email FROM users"


def test_where():
    sql, params = QueryBuilder("users").where("age > ?", 18).build()
    assert "WHERE age > ?" in sql
    assert params == [18]


def test_multiple_where_and():
    sql, params = (
        QueryBuilder("users")
        .where("age > ?", 18)
        .where("active = ?", True)
        .build()
    )
    assert "WHERE age > ? AND active = ?" in sql
    assert params == [18, True]


def test_order_by():
    sql, _ = QueryBuilder("users").order_by("name").build()
    assert sql == "SELECT * FROM users ORDER BY name ASC"


def test_where_before_order():
    sql, _ = (
        QueryBuilder("users")
        .where("active = ?", True)
        .order_by("name")
        .build()
    )
    # WHERE must come before ORDER BY
    where_pos = sql.index("WHERE")
    order_pos = sql.index("ORDER BY")
    assert where_pos < order_pos


def test_limit():
    sql, _ = QueryBuilder("users").limit(10).build()
    assert "LIMIT 10" in sql


def test_limit_offset():
    sql, _ = QueryBuilder("users").limit(10).offset(20).build()
    assert "LIMIT 10" in sql
    assert "OFFSET 20" in sql


def test_full_query():
    sql, params = (
        QueryBuilder("products")
        .select("name", "price")
        .where("price > ?", 100)
        .where("category = ?", "electronics")
        .order_by("price", "DESC")
        .limit(10)
        .offset(0)
        .build()
    )
    assert "SELECT name, price FROM products" in sql
    assert "WHERE price > ? AND category = ?" in sql
    assert "ORDER BY price DESC" in sql
    assert "LIMIT 10" in sql
    assert "OFFSET 0" in sql
    assert params == [100, "electronics"]
