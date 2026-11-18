"""Команды проекта (работают одинаково в Windows и Linux).

    python tasks.py test     модульные тесты
    python tasks.py spec     тесты из спецификации УВМ
    python tasks.py errors   примеры ошибок ассемблера
"""

import glob
import subprocess
import sys

PYTHON = sys.executable
ARGS_WITH_TASK = 2
EXIT_USAGE = 2


def run(*args):
    """Запустить команду, вывести её и вернуть код завершения."""
    print(">", "python", " ".join(args))
    return subprocess.call([PYTHON, *args])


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


TASKS = {
    "test": task_test,
    "spec": task_spec,
    "errors": task_errors,
}


def main():
    """Выполнить задачу, имя которой передано в аргументе."""
    if len(sys.argv) != ARGS_WITH_TASK or sys.argv[1] not in TASKS:
        print(__doc__)
        return EXIT_USAGE
    return TASKS[sys.argv[1]]()


if __name__ == "__main__":
    sys.exit(main())
