
from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar

from .errors import ConfigSyntaxError


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int
    column: int


class Lexer:
    NUMBER = re.compile(r"[+-]?\d+\.?\d*[eE][+-]?\d+|[+-]?\d+\.?\d*")
    NAME = re.compile(r"[A-Z]+")
    WS = re.compile(r"[ \t\r\n]+")

    PUNCTUATION: ClassVar[dict[str, str]] = {
    "{": "LBRACE",
    "}": "RBRACE",
    ",": "COMMA",
    "=": "EQUAL",
    ";": "SEMICOLON",
    "[": "LBRACKET",
    "]": "RBRACKET",
    ".": "DOT",
    }

    def __init__(self, text: str):
        self.text = text
        self.i = 0
        self.line = 1
        self.column = 1

    def _advance(self, text: str) -> None:
        for char in text:
            if char == "\n":
                self.line += 1
                self.column = 1
            else:
                self.column += 1
        self.i += len(text)

    def _token(
        self,
        kind: str,
        value: str,
        line: int,
        column: int,
    ) -> Token:
        return Token(kind, value, line, column)

    def _skip_whitespace(self) -> bool:
        match = self.WS.match(self.text, self.i)
        if not match:
            return False

        self._advance(match.group())
        return True

    def _skip_single_line_comment(self) -> bool:
        if self.text[self.i] != "*":
            return False
        end = self.text.find("\n", self.i)
        comment = (
            self.text[self.i:]
            if end == -1
            else self.text[self.i:end]
        )
        self._advance(comment)
        return True

    def _skip_multiline_comment(self) -> bool:
        if not self.text.startswith("=begin", self.i):
            return False
        start_line = self.line
        start_column = self.column
        end = self.text.find("=end", self.i + len("=begin"))
        if end == -1:
            raise ConfigSyntaxError(
                "незавершённый многострочный комментарий",
                start_line,
                start_column,
            )
        comment_end = end + len("=end")
        self._advance(self.text[self.i:comment_end])
        return True

    def _read_string(self, line: int, column: int) -> Token:
        start = self.i
        end = start + 1
        while end < len(self.text) and self.text[end] != "'":
            if self.text[end] == "\n":
                raise ConfigSyntaxError(
                    "строка не может содержать перевод строки",
                    line,
                    column,
                )
            end += 1
        if end >= len(self.text):
            raise ConfigSyntaxError(
                "незавершённая строка",
                line,
                column,
            )
        value = self.text[start + 1:end]
        raw = self.text[start:end + 1]
        self._advance(raw)
        return self._token("STRING", value, line, column)

    def _read_number(self, line: int, column: int) -> Token | None:
        match = self.NUMBER.match(self.text, self.i)
        if not match:
            return None
        value = match.group()
        self._advance(value)
        return self._token("NUMBER", value, line, column)

    def _read_name(self, line: int, column: int) -> Token | None:
        match = self.NAME.match(self.text, self.i)
        if not match:
            return None
        value = match.group()
        self._advance(value)
        return self._token("NAME", value, line, column)

    def _read_set_keyword(
        self,
        line: int,
        column: int,
    ) -> Token | None:
        if not self.text.startswith("set", self.i):
            return None
        end = self.i + len("set")
        if end < len(self.text) and self.text[end] not in " \t\r\n":
            return None
        self._advance("set")
        return self._token("SET", "set", line, column)

    def _read_punctuation(
        self,
        line: int,
        column: int,
    ) -> Token | None:
        char = self.text[self.i]
        kind = self.PUNCTUATION.get(char)
        if kind is None:
            return None
        self._advance(char)
        return self._token(kind, char, line, column)

    def _read_token(self) -> Token:
        line = self.line
        column = self.column
        if self.text[self.i] == "'":
            return self._read_string(line, column)
        token = self._read_punctuation(line, column)
        if token is not None:
            return token
        token = self._read_number(line, column)
        if token is not None:
            return token
        token = self._read_set_keyword(line, column)
        if token is not None:
            return token
        token = self._read_name(line, column)
        if token is not None:
            return token
        char = self.text[self.i]
        raise ConfigSyntaxError(
            f"неожиданный символ {char!r}",
            line,
            column,
        )

    def tokens(self) -> Iterator[Token]:
        while self.i < len(self.text):
            if self._skip_whitespace():
                continue
            if self._skip_single_line_comment():
                continue
            if self._skip_multiline_comment():
                continue
            yield self._read_token()
        yield Token("EOF", "", self.line, self.column)
