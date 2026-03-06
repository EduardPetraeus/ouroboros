"""Tests for template_engine module."""

from template_engine import render


def test_single_variable():
    """A single variable should be replaced correctly."""
    result = render("Hello, {{ name }}!", {"name": "World"})
    assert result == "Hello, World!"


def test_multiple_occurrences_same_variable():
    """The same variable appearing multiple times must ALL be replaced."""
    template = "{{ name }} is great. I love {{ name }}. Did I mention {{ name }}?"
    result = render(template, {"name": "Python"})
    assert result == "Python is great. I love Python. Did I mention Python?"
    assert "{{" not in result


def test_two_different_variables_repeated():
    """Two different variables, each appearing twice, must all be replaced."""
    template = "{{ greeting }}, {{ name }}! {{ greeting }} again, {{ name }}!"
    result = render(template, {"greeting": "Hello", "name": "Alice"})
    assert result == "Hello, Alice! Hello again, Alice!"


def test_default_value():
    """Variables with a default filter should use the default when not in context."""
    template = "Color: {{ color | default: blue }}"
    result = render(template, {})
    assert result == "Color: blue"


def test_repeated_variable_with_default():
    """A variable with default, used twice, must replace both occurrences."""
    template = "{{ x | default: 0 }} and {{ x | default: 0 }}"
    result = render(template, {})
    assert result == "0 and 0"
    assert "{{" not in result
