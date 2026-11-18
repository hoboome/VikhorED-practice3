"""Общие функции для тестов."""

import contextlib
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRAMS = os.path.join(ROOT, "programs")


def program_path(*parts):
    """Путь к файлу в каталоге programs."""
    return os.path.join(PROGRAMS, *parts)


def call_cli(main, argv):
    """Вызвать main() консольной программы, вернуть (код, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()
