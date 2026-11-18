"""Перевод текста программы (формат CSV) в промежуточное представление.

Промежуточное представление — список словарей вида
``{"op": "LOAD", "A": 25, "B": 196, "C": 752, "line": 3}``.
"""

import csv
import io

from .isa import COMMANDS, field_limit

COMMENT_MARK = "#"
HEX_PREFIX = "0x"


class AsmError(Exception):
    """Ошибка в тексте программы с номером строки."""

    def __init__(self, line, message):
        """Запомнить номер строки и текст ошибки."""
        super().__init__(f"строка {line}: {message}")
        self.line = line


def to_number(text, line):
    """Преобразовать операнд в целое неотрицательное число."""
    text = text.strip()
    base = 16 if text.lower().startswith(HEX_PREFIX) else 10
    try:
        value = int(text, base)
    except ValueError:
        raise AsmError(line, f"операнд '{text}' не является числом") from None
    if text.startswith("-"):
        raise AsmError(line, f"операнд {text} отрицательный")
    return value


def is_skipped(row):
    """Пустая строка или комментарий."""
    cells = [cell.strip() for cell in row]
    return not any(cells) or cells[0].startswith(COMMENT_MARK)


def translate_row(row, line):
    """Перевести одну строку CSV в команду промежуточного представления."""
    name = row[0].strip().upper()
    if name not in COMMANDS:
        raise AsmError(line, f"неизвестная команда '{row[0].strip()}'")
    spec = COMMANDS[name]
    operands = row[1:]
    expected = len(spec["fields"])
    if len(operands) != expected:
        raise AsmError(line, f"{name} ожидает операндов: {expected}, "
                             f"указано: {len(operands)}")
    command = {"op": name, "A": spec["opcode"]}
    for (field, first, last), text in zip(spec["fields"], operands):
        value = to_number(text, line)
        limit = field_limit(first, last)
        if value > limit:
            raise AsmError(line, f"{name}: поле {field} = {value} больше "
                                 f"допустимого {limit}")
        command[field] = value
    command["line"] = line
    return command


def translate(text):
    """Перевести весь текст программы в список команд."""
    program = []
    reader = csv.reader(io.StringIO(text))
    for line, row in enumerate(reader, start=1):
        if not is_skipped(row):
            program.append(translate_row(row, line))
    return program


def describe(command):
    """Поля команды в виде ``A=25, B=196, C=752``."""
    spec = COMMANDS[command["op"]]
    names = ["A"] + [field for field, _first, _last in spec["fields"]]
    return ", ".join(f"{name}={command[name]}" for name in names)
