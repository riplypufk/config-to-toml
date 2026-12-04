class ConfigSyntaxError(Exception):
    """Ошибка синтаксического анализа учебного языка."""

    def __init__(self, message: str, line: int, column: int):
        """Сохраняет сообщение и позицию ошибки."""
        self.message = message
        self.line = line
        self.column = column
        super().__init__(
            f"строка {line}, столбец {column}: {message}"
        )
