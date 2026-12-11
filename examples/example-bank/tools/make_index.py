#!/usr/bin/env python3
"""Render INDEX.md from catalog.json. Standard library only.

catalog.json is a list of objects with these keys:
  id, slug, kind, title, topic, mentions, one_line
kind is one of coding, system-design, ml-system-design, ml-fundamentals, behavioral.

  python3 tools/make_index.py        rewrite INDEX.md and check that every folder is listed
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"coding": ("Coding", "coding"), "system-design": ("System design", "design"),
         "ml-system-design": ("ML system design", "design"), "ml-fundamentals": ("ML fundamentals", "ml"),
         "behavioral": ("Behavioral", "behavioral")}


def cell(text: str) -> str:
    return str(text).replace("|", "/").replace("\n", " ").strip()


def main() -> int:
    items = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    folders = {p.name.split("_")[0]: p for d in ("coding", "design", "ml", "behavioral")
               for p in (ROOT / d).glob("*_*") if p.is_dir()}
    out = ["# Index", "",
           "This file lists every question in the bank. `Mentions` counts the distinct reports or pages "
           "that showed the question. `Topic` is the matching topic id in "
           "`topics.md`. The last column gives the optimal approach, "
           "so read it only after an attempt.", ""]
    for kind, (label, _) in KINDS.items():
        rows = [x for x in items if x["kind"] == kind]
        if not rows:
            continue
        out += [f"## {label} ({len(rows)})", "", "| Id | Question | Topic | Mentions | Optimal approach |",
                "|---|---|---|---|---|"]
        for x in rows:
            folder = folders.get(x["id"])
            link = f"[{x['id']}]({folder.relative_to(ROOT).as_posix()}/)" if folder else x["id"]
            out.append(f"| {link} | {cell(x['title'])} | {x.get('topic', '')} | {x.get('mentions', 1)} | {cell(x.get('one_line', ''))} |")
        out.append("")
    (ROOT / "INDEX.md").write_text("\n".join(out), encoding="utf-8")
    listed = {x["id"] for x in items}
    missing = sorted(listed - set(folders))
    unlisted = sorted(set(folders) - listed)
    print(f"INDEX.md lists {len(items)} questions")
    if missing:
        print("in catalog.json but no folder: " + ", ".join(missing))
    if unlisted:
        print("folder but not in catalog.json: " + ", ".join(unlisted))
    return 1 if missing or unlisted else 0


if __name__ == "__main__":
    sys.exit(main())
