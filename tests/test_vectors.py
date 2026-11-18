"""Основная задача: popcnt() над вектором длины 5, результат в новый."""

import os
import tempfile
import unittest

from helpers import call_cli, program_path
from uvm import assembler, interpreter

CASES = (
    ("vector_small", 100, 110, [1, 2, 3, 4, 5]),
    ("vector_masks", 500, 510, [255, 256, 511, 1023, 4095]),
    ("vector_edge", 1000, 1010, [0, 67108863, 43690, 65535, 33554432]),
)


def dump_text(name, cells):
    """Выполнить программу и вернуть текст XML-дампа."""
    with tempfile.TemporaryDirectory() as folder:
        binary = os.path.join(folder, "p.bin")
        dump = os.path.join(folder, "d.xml")
        call_cli(assembler.main, [program_path(f"{name}.csv"), binary])
        call_cli(interpreter.main, [binary, dump, cells])
        with open(dump, encoding="utf-8") as file:
            return file.read()


def cell_line(address, value):
    """Строка XML-дампа для одной ячейки."""
    return f'<cell address="{address}">{value}</cell>'


class VectorTaskTest(unittest.TestCase):
    """Три программы с разными данными."""

    def test_new_vector_has_popcounts(self):
        """Исходный вектор не изменился, в новом — popcnt элементов."""
        for name, source, target, data in CASES:
            with self.subTest(program=name):
                text = dump_text(name, f"{source}-{target + 4}")
                for i, value in enumerate(data):
                    ones = bin(value).count("1")
                    self.assertIn(cell_line(source + i, value), text)
                    self.assertIn(cell_line(target + i, ones), text)

    def test_matches_expected_files(self):
        """Дамп совпадает с programs/expected/*.xml."""
        for name, source, target, _data in CASES:
            with self.subTest(program=name):
                text = dump_text(name, f"{source}-{target + 4}")
                path = program_path("expected", f"{name}.xml")
                with open(path, encoding="utf-8") as file:
                    self.assertEqual(text, file.read())


if __name__ == "__main__":
    unittest.main()
