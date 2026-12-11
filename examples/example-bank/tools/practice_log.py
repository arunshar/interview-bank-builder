#!/usr/bin/env python3
"""A small spaced-review log for the bank. Standard library only.

  python3 tools/practice_log.py log x001 pass 22     record one attempt (pass, slow or fail, minutes)
  python3 tools/practice_log.py due                  list the questions due today, most urgent first
  python3 tools/practice_log.py due --today 2027-01-05 --limit 10

The log is attempts/log.csv (date, id, result, minutes) and it is append-only. Each
question's box (1 to 4) is rebuilt by replaying the log:

  fail   back to box 1, due again in 1 day
  slow   the box stays, and the gap is the gap of the box below (at least 1 day)
  pass   one box up (4 at most), and the gap is that box's gap

The gaps are 1, 3, 7 and 14 days. A question never attempted is due now, and among those
the one with the most mentions in catalog.json comes first.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "attempts" / "log.csv"
HEADER = ["date", "id", "result", "minutes"]
RESULTS = ("pass", "slow", "fail")
GAPS = {1: 1, 2: 3, 3: 7, 4: 14}


def next_state(box: int, result: str, day: date) -> tuple[int, date]:
    """Return the new box and the next due date after one attempt."""
    if result == "fail":
        return 1, day + timedelta(days=GAPS[1])
    if result == "slow":
        return box, day + timedelta(days=GAPS[max(1, box - 1)])
    new_box = min(box + 1, 4)
    return new_box, day + timedelta(days=GAPS[new_box])


def read_log(path: Path = LOG) -> list[dict]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    # utf-8-sig accepts a log that a spreadsheet saved with a byte order mark.
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if [(h or "").strip() for h in reader.fieldnames or []] != HEADER:
            raise SystemExit(f"{path} must start with the header {','.join(HEADER)}")
        rows = [{(k or "").strip(): (v or "").strip() for k, v in row.items()} for row in reader]
    for i, row in enumerate(rows, start=2):
        if row["result"] not in RESULTS:
            raise SystemExit(f"{path} line {i}: result must be pass, slow or fail")
        try:
            date.fromisoformat(row["date"])
            ok = len(row["date"]) == 10
        except (ValueError, TypeError):
            ok = False
        if not ok:
            raise SystemExit(f"{path} line {i}: date must be YYYY-MM-DD")
    return rows


def replay(rows: list[dict]) -> dict[str, tuple[int, date, date]]:
    """Map each question id to (box, next due date, last attempt date)."""
    state: dict[str, tuple[int, date, date]] = {}
    for row in sorted(rows, key=lambda r: date.fromisoformat(r["date"])):
        day = date.fromisoformat(row["date"])
        box = state[row["id"]][0] if row["id"] in state else 1
        box, due = next_state(box, row["result"], day)
        state[row["id"]] = (box, due, day)
    return state


def load_catalog() -> list[dict]:
    path = ROOT / "catalog.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def due_list(catalog: list[dict], state: dict, today: date) -> list[dict]:
    """Questions due on `today`: never attempted first (most mentions first), then the oldest due."""
    out = []
    for order, item in enumerate(catalog):
        s = state.get(item["id"])
        if s is None or s[1] <= today:
            out.append((s is not None, s[1] if s else date.min, -int(item.get("mentions", 1)), order, item))
    return [x[-1] for x in sorted(out, key=lambda x: x[:4])]


def append(path: Path, row: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    new = not path.exists() or path.stat().st_size == 0
    if not new:
        with open(path, "rb") as f:
            f.seek(-1, 2)
            if f.read(1) != b"\n":
                with open(path, "a", encoding="utf-8") as g:
                    g.write("\n")
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(HEADER)
        w.writerow(row)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Spaced review for the bank's questions.")
    sub = ap.add_subparsers(dest="verb", required=True)
    lg = sub.add_parser("log")
    lg.add_argument("id")
    lg.add_argument("result", choices=RESULTS)
    lg.add_argument("minutes", type=float)
    lg.add_argument("--date", type=date.fromisoformat, default=None)
    du = sub.add_parser("due")
    du.add_argument("--today", type=date.fromisoformat, default=None)
    du.add_argument("--limit", type=int, default=5)
    a = ap.parse_args(argv[1:])
    if a.verb == "due" and a.limit < 1:
        raise SystemExit("--limit must be at least 1")
    catalog = load_catalog()
    if a.verb == "log":
        ids = {x["id"] for x in catalog}
        if ids and a.id not in ids:
            raise SystemExit(f"{a.id} is not in catalog.json")
        if not math.isfinite(a.minutes) or a.minutes < 0:
            raise SystemExit("minutes must be a finite number, 0 or more")
        day = a.date or date.today()
        read_log()  # refuse to append to a broken log
        append(LOG, [day.isoformat(), a.id, a.result, f"{a.minutes:g}"])
        box, due = replay(read_log())[a.id][:2]
        print(f"logged {a.id} {a.result}; box {box}, due again {due.isoformat()}")
        return 0
    today = a.today or date.today()
    state = replay(read_log())
    rows = due_list(catalog, state, today)
    print(f"{len(rows)} question(s) due on {today.isoformat()}. Showing up to {a.limit}.")
    for item in rows[: a.limit]:
        s = state.get(item["id"])
        where = f"box {s[0]}, last {s[2].isoformat()}" if s else "never attempted"
        print(f"{item['id']}  {item.get('topic', ''):4}  mentions {item.get('mentions', 1)}  {where}  {item['title']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
