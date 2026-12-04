import pytest

from src.configlang.errors import ConfigSyntaxError
from src.configlang.parser import Parser


def test_unclosed_string():
    with pytest.raises(ConfigSyntaxError, match="незавершённая строка"):
        Parser("set A = 'abc;").parse()


def test_unclosed_comment():
    with pytest.raises(
        ConfigSyntaxError,
        match="незавершённый многострочный комментарий",
    ):
        Parser("=begin\nhello").parse()


def test_bad_character():
    with pytest.raises(ConfigSyntaxError, match="неожиданный символ"):
        Parser("set A = @;").parse()
