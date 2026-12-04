
from __future__ import annotations

import argparse
import sys

from .errors import ConfigSyntaxError
from .evaluator import Evaluator
from .parser import Parser
from .toml_writer import to_toml


def main() -> int:
    """Запускает преобразование конфигурационного файла."""
    argument_parser = argparse.ArgumentParser(
        description="Преобразование учебного языка в TOML"
    )
    argument_parser.add_argument("input", help="путь к входному файлу")
    args = argument_parser.parse_args()

    try:
        with open(args.input, encoding="utf-8") as file:
            source = file.read()

        document = Parser(source).parse()
        values = Evaluator(document).evaluate()
        output = to_toml(values)

        if output:
            sys.stdout.write(output + "\n")
        return 0

    except (ConfigSyntaxError, OSError, ValueError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
