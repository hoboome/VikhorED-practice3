"""Интерпретатор УВМ.

Запуск: ``python -m uvm.interpreter ПРОГРАММА.bin ДАМП.xml НАЧАЛО-КОНЕЦ``
"""

import argparse
import sys

from .codegen import DecodeError
from .vm import DATA_CELLS, VirtualMachine, VmError
from .xml_dump import RangeError, parse_range, save_dump

EXIT_OK = 0
EXIT_ERROR = 1


def parse_args(argv):
    """Разобрать аргументы командной строки."""
    parser = argparse.ArgumentParser(
        prog="python -m uvm.interpreter",
        description="Интерпретатор учебной виртуальной машины (вариант 6).")
    parser.add_argument("program", help="двоичный файл программы")
    parser.add_argument("dump", help="файл для дампа памяти (XML)")
    parser.add_argument("range", help="диапазон адресов дампа, например "
                                      "100-104")
    return parser.parse_args(argv)


def execute(args):
    """Выполнить программу и сохранить дамп памяти."""
    start, end = parse_range(args.range, DATA_CELLS)
    with open(args.program, "rb") as file:
        machine = VirtualMachine(file.read())
    executed = machine.run()
    save_dump(args.dump, machine.data_memory, start, end)
    print(f"Выполнено команд: {executed}")
    print(f"Дамп памяти {start}-{end} записан в {args.dump}")


def main(argv=None):
    """Точка входа интерпретатора; возвращает код завершения."""
    args = parse_args(argv)
    try:
        execute(args)
    except OSError as error:
        print(f"Ошибка: {error.filename}: {error.strerror}", file=sys.stderr)
        return EXIT_ERROR
    except (RangeError, DecodeError, VmError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
