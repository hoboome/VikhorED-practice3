"""Ассемблер УВМ.

Запуск: ``python -m uvm.assembler ПРОГРАММА.csv РЕЗУЛЬТАТ.bin [--test]``
"""

import argparse
import os
import sys

from .codegen import assemble, assemble_command, hex_bytes
from .translator import AsmError, describe, translate

EXIT_OK = 0
EXIT_ERROR = 1


def parse_args(argv):
    """Разобрать аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="python -m uvm.assembler",
        description="Ассемблер учебной виртуальной машины (вариант 6).")
    parser.add_argument("source", help="исходный файл программы (CSV)")
    parser.add_argument("output", help="двоичный файл-результат")
    parser.add_argument("-t", "--test", action="store_true",
                        help="режим тестирования: вывести поля и байты")
    return parser.parse_args(argv)


def load_source(path):
    """Прочитать текст программы."""
    with open(path, encoding="utf-8-sig") as file:
        return file.read()


def save_binary(path, code):
    """Записать машинный код в файл (каталог создаётся при необходимости)."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "wb") as file:
        file.write(code)


def print_test_view(program):
    """Режим тестирования: поля и байты каждой команды."""
    for command in program:
        print(f"{command['op']:<7}{describe(command)}")
        print(f"       {hex_bytes(assemble_command(command))}")


def main(argv=None):
    """Точка входа ассемблера; возвращает код завершения."""
    args = parse_args(argv)
    try:
        program = translate(load_source(args.source))
    except OSError as error:
        print(f"Ошибка: не удалось открыть {args.source}: {error.strerror}",
              file=sys.stderr)
        return EXIT_ERROR
    except AsmError as error:
        print(f"Ошибка в {args.source}, {error}", file=sys.stderr)
        return EXIT_ERROR
    code = assemble(program)
    try:
        save_binary(args.output, code)
    except OSError as error:
        print(f"Ошибка: не удалось записать {args.output}: "
              f"{error.strerror}", file=sys.stderr)
        return EXIT_ERROR
    if args.test:
        print_test_view(program)
    print(f"Ассемблировано команд: {len(program)}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
