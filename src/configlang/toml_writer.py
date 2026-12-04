
from decimal import Decimal

from .ast import Array, Number, String, Value


def value_to_toml(value: Value) -> str:
    """Преобразует значение AST в TOML."""
    if isinstance(value, Number):
        number = Decimal(value.raw).normalize()
        return format(number, "f")

    if isinstance(value, String):
        escaped = value.value.replace("\\", "\\\\")
        escaped = escaped.replace('"', '\\"')
        return f'"{escaped}"'

    if isinstance(value, Array):
        items = [value_to_toml(item) for item in value.items]
        return "[" + ", ".join(items) + "]"

    raise TypeError(f"Неизвестный тип значения: {type(value)!r}")


def to_toml(values: list[Value]) -> str:
    """Формирует TOML с автоматически созданными ключами."""
    lines = [
        f"a{index} = {value_to_toml(value)}"
        for index, value in enumerate(values)
    ]
    return "\n".join(lines)
