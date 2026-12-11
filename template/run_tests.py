#!/usr/bin/env python3
"""Run the coding tests with the standard library only (no pytest needed).

  python3 run_tests.py                          reference solutions, all folders (must be green)
  python3 run_tests.py {{P}}003                     reference solution of folders starting with {{P}}003
  python3 run_tests.py --target exercise {{P}}001   your practice file for {{P}}001
  python3 run_tests.py --target candidate {{P}}001  the planted-bug AI review card for {{P}}001
  python3 run_tests.py --summary ...            one line per folder instead of unittest output

BANK_TARGET in the environment sets the default target.
"""
from __future__ import annotations

import argparse
import importlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from bankkit import TARGETS, install, resolve_target  # noqa: E402


def run_folder(folder: Path, target: str, stream) -> unittest.TestResult:
    """Run one folder's tests against `target` while that folder's modules are loaded."""
    for name in ("solution", "test_solution"):
        sys.modules.pop(name, None)
    sys.path.insert(0, str(folder))
    try:
        result = unittest.TestResult()
        try:
            install(folder, target)
            # import_module raises on an import error, where loadTestsFromName would hide it
            # inside a placeholder test that counts as one run.
            suite = unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module("test_solution"))
        except Exception as exc:  # an import error in the target or the tests counts as a failure
            result.errors.append((folder.name, f"{type(exc).__name__}: {exc}"))
            result.testsRun = 0
            print(f"{folder.name}: {type(exc).__name__}: {exc}", file=stream)
            return result
        runner = unittest.TextTestRunner(stream=stream, verbosity=1)
        return runner.run(suite)
    finally:
        sys.path.remove(str(folder))
        sys.modules.pop("solution", None)
        sys.modules.pop("test_solution", None)


EMPTY = "coding/ has no questions yet. Build the bank first (see docs/TUTORIAL.md in interview-bank-builder)."


def folders_for(prefix: str, target: str) -> list[Path]:
    coding = ROOT / "coding"
    if not coding.is_dir():
        return []
    folders = sorted(p for p in coding.iterdir() if p.is_dir() and p.name.startswith(prefix))
    if target == "candidate":
        folders = [p for p in folders if (p / TARGETS["candidate"]).exists()]
    return folders


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Run the bank's coding tests.")
    ap.add_argument("prefix", nargs="?", default="")
    ap.add_argument("--target", choices=sorted(TARGETS), default=None)
    ap.add_argument("--summary", action="store_true", help="one line per folder")
    a = ap.parse_args(argv[1:])
    target = a.target or resolve_target("solution")
    folders = folders_for(a.prefix, target)
    if not a.prefix and not folders_for("", "solution"):
        print(EMPTY)
        return 0
    if not folders:
        if target == "candidate" and folders_for(a.prefix, "solution"):
            print(f"{a.prefix} has no ai_candidate.py. The AI review cards are in: "
                  + ", ".join(p.name[:4] for p in folders_for("", "candidate")))
        else:
            print(f"no coding folder starts with {a.prefix!r}. Pass an id such as {{P}}001, "
                  "or open a file inside coding/{{P}}NNN_slug/ before you run the task.")
        return 1
    missing = [p.name for p in folders
               if not (p / TARGETS[target]).exists() or not (p / "test_solution.py").exists()]
    if missing:
        print(f"missing {TARGETS[target]} or test_solution.py in: " + ", ".join(missing))
        return 1
    ran, failed = 0, []
    for folder in folders:
        stream = io.StringIO() if a.summary else sys.stderr
        result = run_folder(folder, target, stream)
        ok = result.wasSuccessful() and result.testsRun > 0
        ran += result.testsRun
        if not ok:
            failed.append(folder.name)
        if a.summary:
            if result.testsRun == 0:
                print(f"FAIL  {folder.name}  {result.errors[0][1] if result.errors else 'no tests ran'}")
            else:
                bad = len(result.failures) + len(result.errors)
                passed = result.testsRun - bad
                print(f"{'PASS' if ok else 'FAIL'}  {folder.name}  {passed}/{result.testsRun} tests pass")
    print(f"target {target}: {len(folders)} coding folders checked, {ran} tests run")
    if failed:
        print("failing folders: " + ", ".join(failed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
