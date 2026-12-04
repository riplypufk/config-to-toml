
from __future__ import annotations

from .ast import (
    Array,
    Assignment,
    Document,
    Expression,
    Reference,
    Value,
)
from .errors import ConfigSyntaxError


class Evaluator:
    """Вычисляет константы и самостоятельные выражения."""

    def __init__(self, document: Document):
        """Создаёт окружение констант."""
        self.document = document
        self.env: dict[str, Value] = {}

    def evaluate(self) -> list[Value]:
        """Вычисляет выражения в порядке их появления."""
        results = []

        for statement in self.document.statements:
            if isinstance(statement, Assignment):
                self._evaluate_assignment(statement)
            elif isinstance(statement, Expression):
                results.append(self.resolve(statement.value))

        return results

    def _evaluate_assignment(self, assignment: Assignment) -> None:
        """Вычисляет и сохраняет объявленную константу."""
        value = self.resolve(assignment.value)
        self.env[assignment.name] = value

    def resolve(self, value: Value) -> Value:
        """Рекурсивно вычисляет ссылки и вложенные массивы."""
        if isinstance(value, Reference):
            return self._resolve_reference(value)

        if isinstance(value, Array):
            items = [self.resolve(item) for item in value.items]
            return Array(items)

        return value

    def _resolve_reference(self, reference: Reference) -> Value:
        """Возвращает значение ранее объявленной константы."""
        if reference.name not in self.env:
            message = f"константа {reference.name!r} не определена ранее"
            raise ConfigSyntaxError(message, 1, 1)

        return self.env[reference.name]
