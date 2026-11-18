"""Тесты формирования машинного кода."""

import os
import tempfile
import unittest

from helpers import call_cli, program_path
from uvm import assembler
from uvm.codegen import assemble, assemble_command
from uvm.translator import translate

SPEC_BYTES = [
    [0x19, 0x31, 0x00, 0x78, 0x01, 0x00, 0x00, 0x00, 0x00],
    [0xA3, 0x57, 0x00, 0x74, 0x00, 0x00, 0x00, 0x00, 0x00],
    [0x89, 0x2F, 0x80, 0xF5, 0x01, 0xF9, 0x00, 0x00, 0x00],
    [0xB6, 0xC4, 0x80, 0x5E, 0x00, 0xAC, 0x01, 0x00, 0x00],
]


def spec_program():
    """Промежуточное представление тестов спецификации."""
    with open(program_path("spec_tests.csv"), encoding="utf-8") as file:
        return translate(file.read())


class CodegenTest(unittest.TestCase):
    """Кодирование команд."""

    def test_spec_bytes(self):
        """Байты совпадают с тестами из спецификации."""
        for command, expected in zip(spec_program(), SPEC_BYTES):
            with self.subTest(op=command["op"]):
                self.assertEqual(list(assemble_command(command)), expected)

    def test_program_size(self):
        """Каждая команда занимает 9 байт."""
        self.assertEqual(len(assemble(spec_program())), 36)

    def test_max_fields_do_not_overlap(self):
        """Наибольшие значения полей не залезают в соседние поля."""
        command = translate("LOAD,131071,67108863")[0]
        self.assertEqual(list(assemble_command(command)),
                         [0xD9, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0, 0])


class AssemblerCliTest(unittest.TestCase):
    """Консольная программа ассемблера."""

    def test_writes_binary_and_counts(self):
        """Файл записан, выведено число команд и байты."""
        with tempfile.TemporaryDirectory() as folder:
            output = os.path.join(folder, "sub", "spec.bin")
            argv = [program_path("spec_tests.csv"), output, "--test"]
            code, out, _err = call_cli(assembler.main, argv)
            with open(output, "rb") as file:
                data = file.read()
        self.assertEqual(code, assembler.EXIT_OK)
        self.assertEqual(data, bytes(sum(SPEC_BYTES, [])))
        self.assertIn("Ассемблировано команд: 4", out)
        self.assertIn("0xB6, 0xC4, 0x80, 0x5E, 0x00, 0xAC, 0x01", out)

    def test_error_exit_code(self):
        """Ошибка в программе — код 1 и сообщение со строкой."""
        with tempfile.TemporaryDirectory() as folder:
            argv = [program_path("errors", "too_big.csv"),
                    os.path.join(folder, "e.bin")]
            code, _out, err = call_cli(assembler.main, argv)
        self.assertEqual(code, assembler.EXIT_ERROR)
        self.assertIn("строка 2", err)

    def test_missing_source(self):
        """Нет исходного файла — понятное сообщение."""
        code, _out, err = call_cli(assembler.main, ["nope.csv", "x.bin"])
        self.assertEqual(code, assembler.EXIT_ERROR)
        self.assertIn("не удалось открыть nope.csv", err)


if __name__ == "__main__":
    unittest.main()
