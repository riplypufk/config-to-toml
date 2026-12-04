
from __future__ import annotations

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput

from .ast import (
    Array,
    Assignment,
    Document,
    Expression,
    Number,
    Reference,
    String,
    Value,
)
from .errors import ConfigSyntaxError


GRAMMAR = r"""
    start: statement*

    ?statement: assignment
              | expression

    assignment: "set" NAME "=" value ";"
    expression: value

    ?value: NUMBER       -> number
          | STRING       -> string
          | reference
          | array

    reference: "." "[" NAME "]"

    array: "{" [value ("," value)* [","]] "}"

    NUMBER: /[+-]?\d+\.?\d*[eE][+-]?\d+/
    NAME: /[A-Z]+/
    STRING: /'[^'\r\n]*'/

    MULTILINE_COMMENT: /(?s:=begin.*?=end)/
    COMMENT: /\*[^\n]*/

    %ignore MULTILINE_COMMENT
    %ignore COMMENT
    %ignore /[ \t\r\n]+/
"""


class ASTBuilder(Transformer):
    """Преобразует дерево Lark в собственное AST."""

    def start(self, items):
        """Создаёт документ из разобранных конструкций."""
        return Document(list(items))

    def assignment(self, items):
        """Создаёт объявление константы."""
        return Assignment(str(items[0]), items[1])

    def expression(self, items):
        """Создаёт самостоятельное выражение."""
        return Expression(items[0])

    def number(self, items):
        """Создаёт числовое значение."""
        return Number(str(items[0]))

    def string(self, items):
        """Создаёт строковое значение."""
        raw = str(items[0])
        return String(raw[1:-1])

    def reference(self, items):
        """Создаёт ссылку на константу."""
        return Reference(str(items[0]))

    def array(self, items):
        """Создаёт массив, включая вложенные массивы."""
        return Array(list(items))


class Parser:
    """Синтаксический анализатор учебного языка."""

    def __init__(self, text: str):
        """Инициализирует парсер исходного текста."""
        self.parser = Lark(
            GRAMMAR,
            parser="lalr",
            start="start",
            maybe_placeholders=False,
        )
        self.text = text

    def parse(self) -> Document:
        """Разбирает исходный текст и возвращает AST."""
        try:
            tree = self.parser.parse(self.text)
            return ASTBuilder().transform(tree)
        except UnexpectedInput as error:
            message = "синтаксическая ошибка"
            raise ConfigSyntaxError(
                message,
                error.line or 1,
                error.column or 1,
            ) from error
