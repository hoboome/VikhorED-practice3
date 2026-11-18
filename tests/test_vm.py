"""Тесты виртуальной машины: декодирование, LOAD, READ, WRITE, POPCNT."""

import unittest

from uvm.codegen import DecodeError, assemble, disassemble_command
from uvm.translator import translate
from uvm.vm import VirtualMachine, VmError, popcount

SMALL = 64


def run_text(text):
    """Ассемблировать и выполнить программу, вернуть машину."""
    machine = VirtualMachine(assemble(translate(text)), SMALL)
    machine.run()
    return machine


class DecodeTest(unittest.TestCase):
    """Обратный перевод машинного кода."""

    def test_round_trip(self):
        """Разбор байтов возвращает исходные поля."""
        text = "LOAD,196,752\nREAD,350,232\nWRITE,190,1003,249\n" \
               "POPCNT,786,189,428"
        for command in translate(text):
            decoded = disassemble_command(assemble([command]))
            command.pop("line")
            self.assertEqual(decoded, command)

    def test_unknown_opcode(self):
        """Неизвестный код операции."""
        with self.assertRaisesRegex(DecodeError, "неизвестный код"):
            disassemble_command(bytes(9), 18)

    def test_incomplete_command(self):
        """Неполная команда в конце файла."""
        machine = VirtualMachine(b"\x19\x31\x00", SMALL)
        with self.assertRaisesRegex(DecodeError, "неполная команда"):
            machine.run()


class CommandTest(unittest.TestCase):
    """Выполнение команд."""

    def test_load(self):
        """LOAD: mem[B] = C."""
        self.assertEqual(run_text("LOAD,5,752").data_memory[5], 752)

    def test_read(self):
        """READ: mem[C] = mem[mem[B]]."""
        machine = run_text("LOAD,10,42\nLOAD,1,10\nREAD,1,2")
        self.assertEqual(machine.data_memory[2], 42)

    def test_write(self):
        """WRITE: mem[mem[C] + D] = mem[B]."""
        machine = run_text("LOAD,1,9\nLOAD,2,30\nWRITE,1,2,3")
        self.assertEqual(machine.data_memory[33], 9)

    def test_popcnt(self):
        """POPCNT: mem[C] = popcnt(mem[mem[B] + D])."""
        machine = run_text("LOAD,12,255\nLOAD,1,10\nPOPCNT,1,3,2")
        self.assertEqual(machine.data_memory[3], 8)

    def test_popcount_values(self):
        """Подсчёт единичных битов."""
        for value, ones in ((0, 0), (1, 1), (42, 3), (2 ** 26 - 1, 26)):
            with self.subTest(value=value):
                self.assertEqual(popcount(value), ones)

    def test_memories_separate(self):
        """Память команд не меняется, счётчик команд считает шаги."""
        machine = run_text("LOAD,0,1\nLOAD,1,2")
        self.assertEqual(machine.code_memory[0], 0x19)
        self.assertEqual(machine.executed, 2)

    def test_out_of_memory(self):
        """Обращение за пределы памяти данных."""
        with self.assertRaisesRegex(VmError, "обращение к адресу 100"):
            run_text("LOAD,100,1")
