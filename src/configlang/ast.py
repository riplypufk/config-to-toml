
from __future__ import annotations

from dataclasses import dataclass
from typing import Union


@dataclass(frozen=True)
class Number:
    """Числовое значение в исходной записи."""

    raw: str


@dataclass(frozen=True)
class String:
    """Строковое значение."""

    value: str


@dataclass(frozen=True)
class Reference:
    """Ссылка на ранее объявленную константу."""

    name: str


@dataclass(frozen=True)
class Array:
    """Массив значений."""

    items: list[Value]


Value = Union[Number, String, Reference, Array]


@dataclass(frozen=True)
class Assignment:
    """Объявление константы."""

    name: str
    value: Value


@dataclass(frozen=True)
class Expression:
    """Самостоятельное вычисляемое выражение."""

    value: Value


Statement = Union[Assignment, Expression]


@dataclass(frozen=True)
class Document:
    """Последовательность конструкций исходного документа."""

    statements: list[Statement]
