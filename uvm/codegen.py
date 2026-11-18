"""Перевод промежуточного представления в машинный код и обратно."""

from .isa import COMMAND_SIZE, COMMANDS

BYTE_ORDER = "little"


def assemble_command(command):
    """Упаковать одну команду в 9 байт."""
    word = command["A"]
    for field, first_bit, _last_bit in COMMANDS[command["op"]]["fields"]:
        word |= command[field] << first_bit
    return word.to_bytes(COMMAND_SIZE, BYTE_ORDER)


def assemble(program):
    """Машинный код всей программы."""
    return b"".join(assemble_command(command) for command in program)


def hex_bytes(code):
    """Байты в виде ``0x19, 0x31, ...``."""
    return ", ".join(f"0x{byte:02X}" for byte in code)


class DecodeError(Exception):
    """Машинный код не удаётся разобрать."""


OPCODES = {spec["opcode"]: name for name, spec in COMMANDS.items()}
OPCODE_MASK = 0b111111


def disassemble_command(code, address=0):
    """Разобрать 9 байт машинного кода в команду промежуточного вида."""
    if len(code) != COMMAND_SIZE:
        raise DecodeError(f"адрес {address}: неполная команда, "
                          f"{len(code)} байт из {COMMAND_SIZE}")
    word = int.from_bytes(code, BYTE_ORDER)
    opcode = word & OPCODE_MASK
    if opcode not in OPCODES:
        raise DecodeError(f"адрес {address}: неизвестный код операции "
                          f"{opcode}")
    name = OPCODES[opcode]
    command = {"op": name, "A": opcode}
    for field, first_bit, last_bit in COMMANDS[name]["fields"]:
        mask = (1 << (last_bit - first_bit + 1)) - 1
        command[field] = (word >> first_bit) & mask
    return command
