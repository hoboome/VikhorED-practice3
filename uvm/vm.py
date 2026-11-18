"""Модель УВМ: раздельные память команд и память данных.

Память команд — байты программы (только чтение).
Память данных — массив целых чисел, адресуемый полями B и C (17 бит).
"""

from .codegen import disassemble_command
from .isa import COMMAND_SIZE

DATA_CELLS = 1 << 17


def popcount(value):
    """Количество единичных битов в двоичной записи числа."""
    return bin(value).count("1")


class VmError(Exception):
    """Ошибка во время выполнения программы."""


class VirtualMachine:
    """Интерпретатор машинного кода УВМ."""

    def __init__(self, code, cells=DATA_CELLS):
        """Загрузить программу; память данных заполнена нулями."""
        self.code_memory = bytes(code)
        self.data_memory = [0] * cells
        self.pc = 0
        self.executed = 0
        self.operations = {
            "LOAD": self.do_load,
            "READ": self.do_read,
            "WRITE": self.do_write,
            "POPCNT": self.do_popcnt,
        }

    def get(self, address):
        """Прочитать ячейку памяти данных."""
        self.check(address)
        return self.data_memory[address]

    def put(self, address, value):
        """Записать значение в ячейку памяти данных."""
        self.check(address)
        self.data_memory[address] = value

    def check(self, address):
        """Адрес должен находиться внутри памяти данных."""
        if address >= len(self.data_memory):
            raise VmError(f"обращение к адресу {address}, память данных: "
                          f"0..{len(self.data_memory) - 1}")

    def do_load(self, command):
        """LOAD: mem[B] = C."""
        self.put(command["B"], command["C"])

    def do_read(self, command):
        """READ: mem[C] = mem[mem[B]]."""
        self.put(command["C"], self.get(self.get(command["B"])))

    def do_write(self, command):
        """WRITE: mem[mem[C] + D] = mem[B]."""
        target = self.get(command["C"]) + command["D"]
        self.put(target, self.get(command["B"]))

    def do_popcnt(self, command):
        """POPCNT: mem[C] = popcnt(mem[mem[B] + D]) — число единичных битов."""
        source = self.get(command["B"]) + command["D"]
        self.put(command["C"], popcount(self.get(source)))

    def fetch(self):
        """Прочитать очередную команду и перевести её в промежуточный вид."""
        chunk = self.code_memory[self.pc:self.pc + COMMAND_SIZE]
        return disassemble_command(chunk, self.pc)

    def step(self):
        """Выполнить одну команду."""
        command = self.fetch()
        operation = self.operations.get(command["op"])
        if operation is None:
            raise VmError(f"команда {command['op']} не поддерживается")
        operation(command)
        self.pc += COMMAND_SIZE
        self.executed += 1

    def run(self):
        """Выполнять команды до конца памяти команд."""
        while self.pc < len(self.code_memory):
            self.step()
        return self.executed
