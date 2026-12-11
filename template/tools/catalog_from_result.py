#!/usr/bin/env python3
"""Merge a build_bank.js workflow result into a bank's catalog.json, then render INDEX.md.

  python3 tools/catalog_from_result.py RESULT_FILE BANK_DIR

RESULT_FILE is the workflow's output file (the task-notification names it), or a saved
copy of the result object, or the run's journal.jsonl. The journal lives in
~/.claude/projects/<project>/<session>/subagents/workflows/<runId>/journal.jsonl, and this
tool rebuilds the result from its merge-catalog, solve and coverage-critic entries. New ids are
appended, and updated ids keep their place and their slug (the folder name does not
change) but take the new title, topic, mentions and one-line approach. A failed or empty
one-line approach never replaces an existing one. Standard library only.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def from_journal(text: str) -> dict:
    """Rebuild {items, solved} from a workflow journal.jsonl (one JSON object per line)."""
    labels, results = {}, {}
    for line in text.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("type") == "started":
            labels[row["key"]] = row.get("label") or ""
        elif row.get("type") == "result":
            results[row["key"]] = row.get("result")
    by_label = {labels.get(k, ""): v for k, v in results.items()}
    merge = by_label.get("merge-catalog")
    if not isinstance(merge, dict) or "items" not in merge:
        raise SystemExit("the journal has no finished merge-catalog result with items")
    coverage = by_label.get("coverage-critic")
    added = coverage.get("added", []) if isinstance(coverage, dict) else []
    solved = [v for lab, v in by_label.items() if lab.startswith("solve:") and isinstance(v, dict)]
    solved += [{"id": a["id"], "status": "done", "one_line": a.get("one_line", "")} for a in added]
    return {"items": merge["items"] + added, "solved": solved}


def load_result(path: Path) -> dict:
    text = path.read_text(encoding="utf-8").lstrip()
    first = text.splitlines()[0] if text else ""
    if first.startswith("{") and '"type"' in first and '"launched"' in first:
        return from_journal(text)
    start = text.find("{")
    if start < 0:
        raise SystemExit("the result file holds no JSON object")
    data, _ = json.JSONDecoder().raw_decode(text[start:])
    while isinstance(data, dict) and "result" in data and "items" not in data:
        data = data["result"] if isinstance(data["result"], dict) else json.loads(data["result"])
    if not isinstance(data, dict) or "items" not in data:
        raise SystemExit("the result file has no items; pass the run's journal.jsonl instead")
    return data


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        raise SystemExit(__doc__)
    result = load_result(Path(argv[1]))
    bank = Path(argv[2]).expanduser().resolve()
    cat_path = bank / "catalog.json"
    catalog = json.loads(cat_path.read_text(encoding="utf-8")) if cat_path.exists() else []
    one_line = {s["id"]: s["one_line"] for s in result.get("solved", [])
                if s and s.get("one_line") and s.get("status") != "failed"}
    by_id = {x["id"]: x for x in catalog}
    for it in result["items"]:
        old = by_id.get(it["id"], {})
        row = {"id": it["id"], "slug": old.get("slug", it["slug"]), "kind": it["kind"], "title": it["title"],
               "topic": it.get("topic", ""), "mentions": it.get("mentions", old.get("mentions", 1)),
               "one_line": one_line.get(it["id"], old.get("one_line", ""))}
        if it["id"] in by_id:
            by_id[it["id"]].update(row)
        else:
            catalog.append(row)
            by_id[it["id"]] = row
    cat_path.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"catalog.json now lists {len(catalog)} questions", flush=True)
    return subprocess.run([sys.executable, str(bank / "tools" / "make_index.py")]).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv))
