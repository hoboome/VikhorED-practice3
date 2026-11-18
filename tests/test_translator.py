"""Тесты перевода CSV-программы в промежуточное представление."""

import unittest

from uvm.translator import AsmError, describe, translate

SPEC_PROGRAM = """LOAD,196,752
READ,350,232
WRITE,190,1003,249
POPCNT,786,189,428
"""
SPEC_FIELDS = [
    "A=25, B=196, C=752",
    "A=35, B=350, C=232",
    "A=9, B=190, C=1003, D=249",
    "A=54, B=786, C=189, D=428",
]

ERROR_CASES = {
    "JUMP,1": "неизвестная команда 'JUMP'",
    "READ,1": "ожидает операндов: 2, указано: 1",
    "LOAD,1,2,3": "ожидает операндов: 2, указано: 3",
    "LOAD,x,2": "'x' не является числом",
    "LOAD,-1,2": "отрицательный",
    "LOAD,131072,0": "поле B = 131072 больше допустимого 131071",
    "WRITE,1,2,1024": "поле D = 1024 больше допустимого 1023",
}


class TranslateTest(unittest.TestCase):
    """Разбор корректных программ."""

    def test_spec_fields(self):
        """Поля совпадают с тестами из спецификации."""
        program = translate(SPEC_PROGRAM)
        self.assertEqual([describe(cmd) for cmd in program], SPEC_FIELDS)

    def test_comments_spaces_and_case(self):
        """Комментарии и пустые строки пропускаются, пробелы и регистр
        не важны, число может быть шестнадцатеричным."""
        program = translate("# комментарий\n\n load , 0x10 , 7\n")
        self.assertEqual(program, [{"op": "LOAD", "A": 25, "B": 16,
                                    "C": 7, "line": 3}])

    def test_leading_zero(self):
        """Ведущий ноль не делает число восьмеричным."""
        self.assertEqual(translate("LOAD,010,1")[0]["B"], 10)

    def test_field_limits(self):
        """Наибольшие значения полей проходят."""
        program = translate("WRITE,131071,131071,1023")
        self.assertEqual(program[0]["D"], 1023)


class ErrorTest(unittest.TestCase):
    """Сообщения об ошибках."""


    def test_messages(self):
        """Каждая ошибка сообщается с номером строки."""
        for text, message in ERROR_CASES.items():
            with self.subTest(text=text):
                with self.assertRaises(AsmError) as caught:
                    translate("# первая строка\n" + text)
                self.assertIn(message, str(caught.exception))
                self.assertEqual(caught.exception.line, 2)


if __name__ == "__main__":
    unittest.main()
