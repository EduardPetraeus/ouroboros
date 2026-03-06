from markdown import markdown_to_html


def test_header():
    assert "<h1>Hello</h1>" in markdown_to_html("# Hello")


def test_header_level2():
    assert "<h2>World</h2>" in markdown_to_html("## World")


def test_header_trailing_hashes():
    assert "<h1>Hello</h1>" in markdown_to_html("# Hello #")


def test_paragraph():
    assert "<p>Hello world</p>" in markdown_to_html("Hello world")


def test_bold():
    result = markdown_to_html("This is **bold** text")
    assert "<strong>bold</strong>" in result


def test_italic():
    result = markdown_to_html("This is *italic* text")
    assert "<em>italic</em>" in result


def test_code_block():
    text = "```\nprint('hello')\n```"
    result = markdown_to_html(text)
    assert "<pre><code>" in result
    assert "print('hello')" in result
    assert "</code></pre>" in result


def test_code_block_doesnt_eat_next_line():
    text = "```\ncode\n```\nafter"
    result = markdown_to_html(text)
    assert "<p>after</p>" in result


def test_inline_code():
    result = markdown_to_html("Use `print()` here")
    assert "<code>print()</code>" in result


def test_multiline_paragraph():
    text = "Line one\nLine two\n\nNew paragraph"
    result = markdown_to_html(text)
    assert "<p>Line one Line two</p>" in result
    assert "<p>New paragraph</p>" in result
