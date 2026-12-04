import pytest

from src.configlang.errors import ConfigSyntaxError
from src.configlang.evaluator import Evaluator
from src.configlang.parser import Parser
from src.configlang.toml_writer import to_toml


def convert(text):
    return to_toml(Evaluator(Parser(text).parse()).evaluate())


def test_number():
    assert convert("set PORT = 8080;") == "PORT = 8080\n"


def test_float_and_exponent():
    assert convert("set X = -1.25e+3;") == "X = -1.25e+3\n"


def test_string():
    assert convert("set NAME = 'Alice';") == 'NAME = "Alice"\n'


def test_empty_array():
    assert convert("set ITEMS = {};") == "ITEMS = []\n"


def test_array():
    result = convert("set ITEMS = {1, 'two', 3.5};")
    expected = 'ITEMS = [1, "two", 3.5]\n'
    assert result == expected


def test_nested_array():
    result = convert("set X = {{1, 2}, {'a', {3, 4}}};")
    expected = 'X = [[1, 2], ["a", [3, 4]]]\n'
    assert result == expected


def test_reference():
    assert convert("set A = 42; set B = .[A];") == "A = 42\nB = 42\n"


def test_reference_inside_array():
    source = "set A = 'x'; set B = {.[A], 'y'};"
    expected = 'A = "x"\nB = ["x", "y"]\n'
    assert convert(source) == expected


def test_comments():
    text = """
* comment
set A = 1;
=begin
multiline
comment
=end
set B = {2, 3};
"""
    assert convert(text) == "A = 1\nB = [2, 3]\n"


def test_forward_reference_is_error():
    with pytest.raises(ConfigSyntaxError):
        Evaluator(Parser("set B = .[A]; set A = 1;").parse()).evaluate()


@pytest.mark.parametrize(
    "text",
    [
        "set a = 1;",
        "set A 1;",
        "set A = ;",
        "set A = {1,};",
    ],
)
def test_invalid_or_boundary(text):
    if text == "set A = {1,};":
        assert convert(text) == "A = [1]\n"
    else:
        with pytest.raises(ConfigSyntaxError):
            Parser(text).parse()
