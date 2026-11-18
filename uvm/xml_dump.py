"""Диапазон адресов и дамп памяти данных в формате XML."""

import os
from xml.etree import ElementTree

RANGE_SEPARATOR = "-"
RANGE_PARTS = 2


class RangeError(Exception):
    """Диапазон адресов задан неверно."""


def parse_range(text, cells):
    """Разобрать диапазон ``НАЧАЛО-КОНЕЦ`` (границы включаются)."""
    parts = text.split(RANGE_SEPARATOR)
    if len(parts) != RANGE_PARTS or not all(
            part.strip().isdigit() for part in parts):
        raise RangeError(f"диапазон '{text}' должен иметь вид 100-104")
    start, end = (int(part) for part in parts)
    if start > end:
        raise RangeError(f"начало диапазона {start} больше конца {end}")
    if end >= cells:
        raise RangeError(f"адрес {end} за пределами памяти "
                         f"(0..{cells - 1})")
    return start, end


def build_dump(memory, start, end):
    """XML-дерево с ячейками памяти от ``start`` до ``end``."""
    root = ElementTree.Element("memory", start=str(start), end=str(end))
    for address in range(start, end + 1):
        cell = ElementTree.SubElement(root, "cell", address=str(address))
        cell.text = str(memory[address])
    ElementTree.indent(root)
    return ElementTree.ElementTree(root)


def save_dump(path, memory, start, end):
    """Сохранить дамп в XML-файл."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    build_dump(memory, start, end).write(path, encoding="utf-8",
                                         xml_declaration=True)
