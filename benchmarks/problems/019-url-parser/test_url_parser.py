from url_parser import parse_url


def test_full_url():
    result = parse_url("https://example.com:8080/api/v1?key=val")
    assert result["scheme"] == "https"
    assert result["host"] == "example.com"
    assert result["port"] == 8080
    assert result["path"] == "/api/v1"
    assert result["query"] == {"key": "val"}


def test_no_port():
    result = parse_url("https://example.com/path")
    assert result["host"] == "example.com"
    assert result["port"] is None
    assert result["path"] == "/path"


def test_no_path():
    result = parse_url("https://example.com")
    assert result["host"] == "example.com"
    assert result["port"] is None


def test_query_with_equals_in_value():
    result = parse_url("https://host/path?token=abc=def==")
    assert result["query"]["token"] == "abc=def=="


def test_multiple_query_params():
    result = parse_url("https://host/path?a=1&b=2&c=3")
    assert result["query"] == {"a": "1", "b": "2", "c": "3"}


def test_query_no_path():
    result = parse_url("https://example.com?key=val")
    assert result["host"] == "example.com"
    assert result["path"] == "/"
    assert result["query"] == {"key": "val"}
