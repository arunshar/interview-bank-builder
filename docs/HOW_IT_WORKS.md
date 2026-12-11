# How it works

## One test file, three targets

Every coding folder's `test_solution.py` imports from a module named `solution`. `bankkit.py` decides which file answers to that name:

| Target | File | Expected state |
|---|---|---|
| `solution` | `solution.py` | Every test passes. |
| `exercise` | `exercise.py` | At least one test fails until you solve it. |
| `candidate` | `ai_candidate.py` | At least one test fails until you fix the planted bugs. |

`run_tests.py` (standard library) and `conftest.py` (pytest) load each folder's target just before that folder's tests run, and they remove it afterwards. A test that imports `solution` inside a test method therefore always gets its own folder's file. When a target fails to import, `solution` becomes a placeholder that raises the real error, so a test can never fall back to a reference solution by accident.

## Blank exercises that do not leak the answer

`tools/make_exercises.py` builds each `exercise.py` from `solution.py` with Python's `ast` module. It keeps:

- the signatures that `test_solution.py` or `question.md` name
- the input data types that tests build, such as dataclasses and exceptions
- type aliases and public constants
- the test-input builders listed in `TEST_BUILDERS`

It removes every function body, private helpers that the tests do not use, imports that the kept code does not use (so an import of `heapq` gives no hint), comments, and docstrings except a short label such as "Variant 2". The tool is deterministic, so `make reset` reproduces the committed blank exactly.

When a test method calls a helper that the blank stubs, every test fails even after a correct solve. The tool prints a warning for that case. You then decide whether the helper is a test-input builder (`TEST_BUILDERS`) or part of the answer (`REVIEWED_ANSWERS`).

## The gates

`tools/check_gates.py` checks three things:

1. Every reference solution passes.
2. Every blank exercise imports cleanly and fails at least one test. A blank that passes would mean the tests cannot see your code, and a blank that does not import would hide a broken stub. The gate checks a blank that it generates in a temporary copy of the folder, so a solved `exercise.py` does not fail it. It prints a `GATE NOTE` when the file on disk differs from the blank.
3. Every AI candidate imports cleanly and fails at least one test, and its card has a brief and an answer key.

## The interviewer in Cursor

`.cursor/rules/10-interviewer.mdc` is always on. It forbids writing code into an exercise and forbids quoting the solution files until you run `/grade` or `/reveal`. It reads the Rules section of `process.md` for the round length, the editor and whether AI tools are allowed. `.cursorindexingignore` keeps the solution files, `INDEX.md` and `catalog.json` out of Cursor's automatic index, so they are less likely to reach the chat by accident. The rule and the ignore file are guidance for the model, and they do not guarantee it. The slash commands in `.cursor/commands/` open those files on purpose when you ask. `AGENTS.md` gives Codex the same rules.

## The practice log

`tools/practice_log.py` keeps `attempts/log.csv`, an append-only log of date, id, result and minutes. Replaying the log puts each question in a box from 1 to 4:

| Result | New box | Next gap |
|---|---|---|
| pass | one box up, 4 at most | 1, 3, 7 or 14 days for boxes 1 to 4 |
| slow | the same box | the gap of the box below, at least 1 day |
| fail | box 1 | 1 day |

`make due` lists questions that have never been attempted first, with the most-mentioned first, then the reviews that are due.
