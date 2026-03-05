from csv_parser import parse_csv


def test_simple():
    assert parse_csv("a,b,c\n1,2,3") == [["a", "b", "c"], ["1", "2", "3"]]


def test_quoted_with_comma():
    assert parse_csv('"name","city, state"') == [["name", "city, state"]]


def test_mixed_quoted():
    result = parse_csv('hello,"world, earth",test')
    assert result == [["hello", "world, earth", "test"]]


def test_empty_fields():
    assert parse_csv("a,,c") == [["a", "", "c"]]


def test_multiline():
    text = "a,b\nc,d\ne,f"
    assert parse_csv(text) == [["a", "b"], ["c", "d"], ["e", "f"]]


def test_quoted_no_comma():
    assert parse_csv('"hello","world"') == [["hello", "world"]]
