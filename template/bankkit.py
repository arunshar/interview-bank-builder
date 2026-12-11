"""Shared loader for the bank's three practice targets. Standard library only.

Every coding folder's tests import a module named `solution`. This loader decides
which file in the folder answers to that name:

  solution   the reference solution, `solution.py` (always green)
  exercise   your blank practice file, `exercise.py` (red until you solve it)
  candidate  the planted-bug "AI-written" code, `ai_candidate.py` (red until you fix it)

The target comes from the BANK_TARGET environment variable when it is set.

The loader never puts a coding folder on sys.path. If it did, a failed load could let
`from solution import ...` fall back to the reference solution.py of some folder. When
a target file is missing or does not import, `solution` becomes a placeholder module
whose every attribute raises ImportError with the real cause.
"""
from __future__ import annotations

import importlib.util
import os
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGETS = {"solution": "solution.py", "exercise": "exercise.py", "candidate": "ai_candidate.py"}


class TargetLoadError(ImportError):
    """The chosen target file of a coding folder is missing or failed to import."""


def resolve_target(default: str) -> str:
    target = os.environ.get("BANK_TARGET", default) or default
    if target not in TARGETS:
        raise SystemExit(f"BANK_TARGET must be one of {', '.join(TARGETS)}, not {target!r}")
    return target


def coding_folder(path: str | Path) -> Path | None:
    """Return the {{P}}NNN folder that holds `path`, or None outside coding/."""
    p = Path(path).resolve()
    folder = p if p.is_dir() else p.parent
    return folder if folder.parent == ROOT / "coding" else None


def _placeholder(file: Path, message: str) -> types.ModuleType:
    module = types.ModuleType("solution", message)
    module.__file__ = str(file)
    module.__bank_failed__ = message

    def __getattr__(name: str):
        if name.startswith("__"):
            raise AttributeError(name)
        raise ImportError(message)

    module.__getattr__ = __getattr__
    return module


def install(folder: Path, target: str) -> Path:
    """Load the target file of `folder` as the module `solution` and return its path.

    Raises TargetLoadError when the file is missing or does not import. In that case
    `solution` is left as a placeholder that raises the same error on use."""
    file = folder / TARGETS[target]
    current = sys.modules.get("solution")
    if (current is not None and getattr(current, "__file__", None) == str(file)
            and not hasattr(current, "__bank_failed__")):
        return file
    sys.modules.pop("solution", None)
    rel = f"coding/{folder.name}/{file.name}"
    if not file.exists():
        message = f"{rel} does not exist"
        if target == "exercise":
            message += f". Recreate it with: make reset D={folder.name[:4]}"
        sys.modules["solution"] = _placeholder(file, message)
        raise TargetLoadError(message)
    spec = importlib.util.spec_from_file_location("solution", file)
    module = importlib.util.module_from_spec(spec)
    sys.modules["solution"] = module
    try:
        spec.loader.exec_module(module)
    except Exception as exc:
        message = f"{rel} failed to import: {type(exc).__name__}: {exc}"
        sys.modules["solution"] = _placeholder(file, message)
        raise TargetLoadError(message) from exc
    return file
