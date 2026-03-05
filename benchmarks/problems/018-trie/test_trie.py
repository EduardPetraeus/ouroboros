from trie import Trie


def test_insert_and_search():
    t = Trie()
    t.insert("hello")
    assert t.search("hello") is True


def test_search_prefix_not_word():
    t = Trie()
    t.insert("hello")
    assert t.search("hell") is False  # "hell" was not inserted


def test_search_missing():
    t = Trie()
    t.insert("hello")
    assert t.search("world") is False


def test_starts_with():
    t = Trie()
    t.insert("hello")
    assert t.starts_with("hel") is True
    assert t.starts_with("world") is False


def test_starts_with_empty_trie():
    t = Trie()
    assert t.starts_with("any") is False


def test_delete():
    t = Trie()
    t.insert("hello")
    assert t.delete("hello") is True
    assert t.search("hello") is False


def test_delete_nonexistent():
    t = Trie()
    t.insert("hello")
    assert t.delete("world") is False


def test_delete_preserves_prefix():
    t = Trie()
    t.insert("hello")
    t.insert("hell")
    t.delete("hello")
    assert t.search("hell") is True
    assert t.search("hello") is False
