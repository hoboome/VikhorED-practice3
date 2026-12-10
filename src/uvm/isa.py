"""Система команд УВМ, вариант 6.

Размер каждой команды — 9 байт. Поле A (биты 0–5) — код операции.
Номера битов отсчитываются от младшего бита команды, байты команды
записываются от младшего к старшему (little-endian).

``COMMANDS``: мнемоника -> код операции, поля-операнды
(имя, первый бит, последний бит) и смысл команды.
"""

COMMAND_SIZE = 9
OPCODE_FIELD = ("A", 0, 5)

COMMANDS = {
    "LOAD": {
        "opcode": 25,
        "fields": (("B", 6, 22), ("C", 23, 48)),
        "meaning": "mem[B] = C",
    },
    "READ": {
        "opcode": 35,
        "fields": (("B", 6, 22), ("C", 23, 39)),
        "meaning": "mem[C] = mem[mem[B]]",
    },
    "WRITE": {
        "opcode": 9,
        "fields": (("B", 6, 22), ("C", 23, 39), ("D", 40, 49)),
        "meaning": "mem[mem[C] + D] = mem[B]",
    },
    "POPCNT": {
        "opcode": 54,
        "fields": (("B", 6, 22), ("C", 23, 39), ("D", 40, 49)),
        "meaning": "mem[C] = popcnt(mem[mem[B] + D])",
    },
}


def field_limit(first_bit, last_bit):
    """Наибольшее значение, которое помещается в поле."""
    return (1 << (last_bit - first_bit + 1)) - 1

