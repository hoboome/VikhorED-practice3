"""Команды проекта (работают одинаково в Windows и Linux).

    python tasks.py test     модульные тесты
    python tasks.py spec     тесты из спецификации УВМ
    python tasks.py errors   примеры ошибок ассемблера
    python tasks.py copy     программа копирования массива
    python tasks.py popcnt   тестовая программа команды POPCNT
    python tasks.py vectors  основная задача: popcnt() над вектором длины 5
    python tasks.py all      все проверки подряд
"""

import glob
import os
import subprocess
import sys
from xml.etree import ElementTree

PYTHON = sys.executable
SOURCE_DIR = "src"
ARGS_WITH_TASK = 2
EXIT_FAILED = 1
EXIT_USAGE = 2


def environment():
    """Окружение запуска: каталог src добавлен в путь поиска модулей."""
    env = dict(os.environ)
    old_path = env.get("PYTHONPATH")
    env["PYTHONPATH"] = SOURCE_DIR + (os.pathsep + old_path if old_path
                                      else "")
    return env


def run(*args):
    """Запустить команду, вывести её и вернуть код завершения."""
    print(">", "python", " ".join(args))
    return subprocess.call([PYTHON, *args], env=environment())


def task_test():
    """Все модульные тесты."""
    return run("-m", "unittest", "discover", "-s", "tests", "-v")


def task_spec():
    """Ассемблировать тесты спецификации в режиме тестирования."""
    code = run("-m", "uvm.assembler", "programs/spec_tests.csv",
               "out/spec_tests.bin", "--test")
    if code:
        return code
    with open("out/spec_tests.bin", "rb") as file:
        data = file.read()
    print(f"out/spec_tests.bin: {len(data)} байт")
    print(data.hex(" ").upper())
    return code


def task_errors():
    """Показать сообщения об ошибках на примерах из programs/errors."""
    for path in sorted(glob.glob("programs/errors/*.csv")):
        run("-m", "uvm.assembler", path, "out/error.bin")
    return 0


def assemble_and_run(name, cells):
    """Ассемблировать programs/NAME.csv, выполнить, вывести дамп."""
    binary, dump = f"out/{name}.bin", f"out/{name}.xml"
    code = run("-m", "uvm.assembler", f"programs/{name}.csv", binary)
    if not code:
        code = run("-m", "uvm.interpreter", binary, dump, cells)
    if code:
        return code, {}
    root = ElementTree.parse(dump).getroot()
    return code, {int(cell.get("address")): int(cell.text) for cell in root}


def print_cells(title, cells, addresses):
    """Вывести значения ячеек по списку адресов."""
    values = " ".join(str(cells[address]) for address in addresses)
    print(f"  {title}: {values}")


def task_copy():
    """Копирование массива 100-104 в 200-204 (WRITE) и 300-304 (READ)."""
    code, cells = assemble_and_run("copy_array", "100-304")
    if not code:
        for base in (100, 200, 300):
            print_cells(f"{base}-{base + 4}", cells, range(base, base + 5))
    return code


def task_popcnt():
    """Значения 100-105 и их popcnt в 120-125."""
    code, cells = assemble_and_run("popcnt_test", "100-125")
    if not code:
        print_cells("числа 100-105", cells, range(100, 106))
        print_cells("popcnt 120-125", cells, range(120, 126))
    return code


VECTORS = (
    ("vector_small", 100, 110),
    ("vector_masks", 500, 510),
    ("vector_edge", 1000, 1010),
)
VECTOR_LENGTH = 5


def check_vector(name, source, target):
    """Выполнить программу и сравнить дамп с programs/expected."""
    cells = f"{source}-{target + VECTOR_LENGTH - 1}"
    code, values = assemble_and_run(name, cells)
    if code:
        return code
    print_cells("исходный вектор", values,
                range(source, source + VECTOR_LENGTH))
    print_cells("новый вектор   ", values,
                range(target, target + VECTOR_LENGTH))
    with open(f"out/{name}.xml", encoding="utf-8") as file:
        actual = file.read()
    with open(f"programs/expected/{name}.xml", encoding="utf-8") as file:
        expected = file.read()
    if actual != expected:
        print("  ОШИБКА: дамп отличается от ожидаемого")
        return EXIT_FAILED
    print("  OK: дамп совпадает с programs/expected/" + name + ".xml")
    return 0


def task_vectors():
    """Три программы popcnt() над вектором длины 5."""
    failed = [check_vector(*item) for item in VECTORS]
    return max(failed)


def task_all():
    """Все проверки подряд; результат — наибольший код завершения."""
    steps = (task_test, task_spec, task_errors, task_copy, task_popcnt,
             task_vectors)
    return max(step() for step in steps)


TASKS = {
    "test": task_test,
    "spec": task_spec,
    "errors": task_errors,
    "copy": task_copy,
    "popcnt": task_popcnt,
    "vectors": task_vectors,
    "all": task_all,
}


def main():
    """Выполнить задачу, имя которой передано в аргументе."""
    if len(sys.argv) != ARGS_WITH_TASK or sys.argv[1] not in TASKS:
        print(__doc__)
        return EXIT_USAGE
    return TASKS[sys.argv[1]]()


if __name__ == "__main__":
    sys.exit(main())
