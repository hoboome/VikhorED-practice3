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
