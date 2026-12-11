#!/usr/bin/env python3
"""Check the bank's three gates. Standard library only.

1. Every reference solution passes its tests.
2. Every blank exercise imports cleanly and fails at least one test. The gate checks the
   blank that tools/make_exercises.py generates, in a temporary copy of the folder, so an
   exercise.py that holds your solved attempt does not fail it.
3. Every AI review candidate imports cleanly and fails at least one test, and its
   card has ai_review.md and ai_review_answers.md beside it.

It also warns, without failing, when a blank exercise stubs a function that the tests
call inside a test method to build an input (see TEST_BUILDERS in make_exercises.py).
"""
from __future__ import annotations

import io
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from run_tests import folders_for, run_folder  # noqa: E402

sys.path.insert(0, str(ROOT / "tools"))
from make_exercises import blank_for, builder_warnings  # noqa: E402


def run_blank(folder: Path):
    """Run the folder's tests against a freshly generated blank, in a temporary copy of the folder."""
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / folder.name
        shutil.copytree(folder, copy, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        (copy / "exercise.py").write_text(blank_for(folder), encoding="utf-8")
        return run_folder(copy, "exercise", io.StringIO())


def main() -> int:
    problems: list[str] = []
    notes: list[str] = []
    counts = {"solution": 0, "exercise": 0, "candidate": 0}
    for target in ("solution", "exercise", "candidate"):
        for folder in folders_for("", target):
            if target == "exercise":
                r = run_blank(folder)
                on_disk = folder / "exercise.py"
                if not on_disk.exists():
                    notes.append(f"{folder.name}: exercise.py is missing. Run make reset D={folder.name[:4]} to create it.")
                elif on_disk.read_text(encoding="utf-8") != blank_for(folder):
                    notes.append(f"{folder.name}: exercise.py holds your attempt, so the gate checked a generated "
                                 f"blank. Run make reset D={folder.name[:4]} when you want the blank back.")
            else:
                r = run_folder(folder, target, io.StringIO())
            counts[target] += 1
            broken = r.testsRun == 0
            green = r.wasSuccessful() and r.testsRun > 0
            if target == "solution" and not green:
                problems.append(f"{folder.name}: the reference solution fails")
            elif target != "solution" and broken:
                cause = r.errors[0][1] if r.errors else "?"
                problems.append(f"{folder.name}: the {target} file does not import ({cause})")
            elif target != "solution" and green:
                problems.append(f"{folder.name}: the {target} file passes every test, "
                                "so the tests cannot see it")
            if target == "candidate":
                for need in ("ai_review.md", "ai_review_answers.md"):
                    if not (folder / need).exists():
                        problems.append(f"{folder.name}: {need} is missing")
    print(f"checked {counts['solution']} solutions, {counts['exercise']} exercises, "
          f"{counts['candidate']} AI candidates")
    for p in problems:
        print("GATE FAIL  " + p)
    for n in notes:
        print("GATE NOTE  " + n)
    for folder in folders_for("", "exercise"):
        names = builder_warnings(folder)
        if names:
            print(f"GATE WARN  {folder.name}: the blank exercise stubs {', '.join(names)}, which the tests "
                  "call to build inputs. Add them to TEST_BUILDERS in tools/make_exercises.py if they are "
                  "test-input builders, then rerun it.")
    if problems:
        print(f"{len(problems)} gate failure(s)")
    elif counts["solution"] == 0:
        print("no coding questions yet")
    else:
        print("all gates pass")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
