"""Тесты интерпретатора: аргументы, XML-дамп, копирование массива."""

import os
import tempfile
import unittest
from xml.etree import ElementTree

from helpers import call_cli, program_path
from uvm import assembler, interpreter
from uvm.xml_dump import RangeError, parse_range

ARRAY = [7, 15, 255, 1024, 99999]


def run_program(name, cells):
    """Ассемблировать и выполнить программу, вернуть (код, out, дамп)."""
    with tempfile.TemporaryDirectory() as folder:
        binary = os.path.join(folder, "p.bin")
        dump = os.path.join(folder, "d.xml")
        call_cli(assembler.main, [program_path(f"{name}.csv"), binary])
        code, out, _err = call_cli(interpreter.main, [binary, dump, cells])
        root = ElementTree.parse(dump).getroot()
    return code, out, root


def values(root):
    """Словарь «адрес → значение» из XML-дампа."""
    return {int(cell.get("address")): int(cell.text) for cell in root}


class RangeTest(unittest.TestCase):
    """Разбор диапазона адресов."""

    def test_valid(self):
        """Корректный диапазон."""
        self.assertEqual(parse_range("100-104", 1000), (100, 104))

    def test_invalid(self):
        """Неверные диапазоны."""
        for text in ("100", "a-b", "5-1", "0-1000", "1-2-3"):
            with self.subTest(text=text):
                with self.assertRaises(RangeError):
                    parse_range(text, 1000)


class CopyArrayTest(unittest.TestCase):
    """Тестовая программа копирования массива."""

    def test_copies(self):
        """Обе копии совпадают с исходным массивом."""
        code, out, root = run_program("copy_array", "100-304")
        self.assertEqual(code, interpreter.EXIT_OK)
        self.assertIn("Выполнено команд: 21", out)
        cells = values(root)
        for base in (100, 200, 300):
            copy = [cells[base + i] for i in range(len(ARRAY))]
            self.assertEqual(copy, ARRAY)

    def test_dump_format(self):
        """Корень <memory start end>, по элементу <cell> на адрес."""
        _code, _out, root = run_program("copy_array", "48-51")
        self.assertEqual(root.tag, "memory")
        self.assertEqual((root.get("start"), root.get("end")), ("48", "51"))
        self.assertEqual(values(root), {48: 0, 49: 0, 50: 200, 51: 0})


class PopcntProgramTest(unittest.TestCase):
    """Тестовая программа команды POPCNT."""

    def test_results(self):
        """В ячейках 120-125 — число единичных битов аргументов."""
        _code, _out, root = run_program("popcnt_test", "120-125")
        self.assertEqual(list(values(root).values()), [0, 3, 3, 8, 1, 26])


class InterpreterErrorTest(unittest.TestCase):
    """Сообщения об ошибках интерпретатора."""

    def test_missing_program(self):
        """Нет двоичного файла."""
        code, _out, err = call_cli(interpreter.main,
                                   ["nope.bin", "d.xml", "0-1"])
        self.assertEqual(code, interpreter.EXIT_ERROR)
        self.assertIn("nope.bin", err)

    def test_bad_range(self):
        """Неверный диапазон."""
        code, _out, err = call_cli(interpreter.main,
                                   ["nope.bin", "d.xml", "9-1"])
        self.assertEqual(code, interpreter.EXIT_ERROR)
        self.assertIn("больше конца", err)
