"""pytest wiring for Cursor's Test Explorer and the debug launch configs.

pytest runs your `exercise.py` by default. Set BANK_TARGET=solution for the reference
code or BANK_TARGET=candidate for the planted-bug AI review card (see bankkit.py).

A folder whose target file does not import gets one collection error that names the
file and the cause, and the other folders still run. With BANK_TARGET=candidate, the
folders that have no ai_candidate.py are left out and listed at the end.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bankkit import TARGETS, TargetLoadError, coding_folder, install, resolve_target  # noqa: E402

TARGET = resolve_target("exercise")
_NO_CARD: set[str] = set()


def _install_for(path) -> None:
    folder = coding_folder(path)
    if folder is not None:
        try:
            install(folder, TARGET)
        except TargetLoadError:
            pass  # `solution` is now a placeholder, so the import in the test shows the cause


def pytest_ignore_collect(collection_path, config):
    if TARGET != "candidate":
        return None
    folder = coding_folder(collection_path)
    if folder is not None and not (folder / TARGETS["candidate"]).exists():
        _NO_CARD.add(folder.name)
        return True
    return None


def pytest_collectstart(collector) -> None:
    path = getattr(collector, "path", None)
    if path is not None and path.name == "test_solution.py":
        _install_for(path)


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item) -> None:
    _install_for(item.path)


def pytest_report_header(config) -> str:
    return f"{{SLUG}}-interview-bank target: {TARGET}"


def pytest_terminal_summary(terminalreporter) -> None:
    if _NO_CARD:
        terminalreporter.write_line(
            f"left out {len(_NO_CARD)} folder(s) with no ai_candidate.py; "
            "only the AI review cards have one")
