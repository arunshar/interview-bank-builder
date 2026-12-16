#!/usr/bin/env python3
"""Write the files from a chat reply into a bank folder. Standard library only.

A chat assistant such as Perplexity cannot write to your disk, so the skill asks it to
print each file between two marker lines:

    === FILE: coding/a001_busiest_window/question.md ===
    ...the file text...
    === END FILE ===

Save the replies as text or Markdown files, then run:

    python3 perplexity/unpack_files.py --bank ~/code/acme-interview-bank reply1.md reply2.md

The tool refuses absolute paths, "..", and any path outside the folders a bank uses. It
will not overwrite a file unless you pass --force. It prints one line per file it wrote.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

START = re.compile(r"^\s*=== FILE: (?P<path>[^=\n]+?) ===\s*$")
END = re.compile(r"^\s*=== END FILE ===\s*$")
ALLOWED_DIRS = {"coding", "design", "ml", "behavioral", "profile"}
ALLOWED_FILES = {"catalog.json", "process.md", "topics.md", "PREP_GUIDE.md"}


def safe_path(rel: str) -> str | None:
    """Return the cleaned relative path, or None when it is not allowed."""
    rel = rel.strip().strip("`").replace("\\", "/")
    if not rel or rel.startswith("/") or re.match(r"^[A-Za-z]:", rel):
        return None
    parts = rel.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return None
    if len(parts) == 1:
        return rel if rel in ALLOWED_FILES else None
    return rel if parts[0] in ALLOWED_DIRS else None


def parse(text: str) -> list[tuple[str, str]]:
    """Return (path, content) pairs. A block that never ends is dropped and reported."""
    files: list[tuple[str, str]] = []
    path: str | None = None
    buf: list[str] = []
    for line in text.splitlines():
        if path is None:
            m = START.match(line)
            if m:
                path, buf = m.group("path"), []
            continue
        if END.match(line):
            files.append((path, "\n".join(buf) + "\n"))
            path = None
        else:
            buf.append(line)
    if path is not None:
        print(f"WARNING: the block for {path} has no END marker, so it was skipped. The reply was probably cut off.",
              file=sys.stderr)
    return files


def strip_fence(content: str) -> str:
    """Remove one code fence that wraps the whole file, which chat tools sometimes add."""
    lines = content.rstrip("\n").split("\n")
    if len(lines) >= 2 and lines[0].startswith("```") and lines[-1].strip() == "```" \
            and not any(l.startswith("```") for l in lines[1:-1]):
        return "\n".join(lines[1:-1]) + "\n"
    return content


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bank", required=True, type=Path, help="the bank folder made by scaffold.py")
    ap.add_argument("--force", action="store_true", help="overwrite files that already exist")
    ap.add_argument("replies", nargs="+", type=Path, help="text or Markdown files that hold chat replies")
    a = ap.parse_args(argv[1:])
    bank = a.bank.expanduser().resolve()
    if not bank.is_dir():
        raise SystemExit(f"{bank} is not a folder. Run scaffold.py first.")
    wrote = skipped = refused = 0
    for reply in a.replies:
        for rel, content in parse(reply.read_text(encoding="utf-8")):
            clean = safe_path(rel)
            if clean is None:
                print(f"REFUSED  {rel}  (path not allowed)")
                refused += 1
                continue
            target = bank / clean
            if target.exists() and not a.force:
                print(f"SKIPPED  {clean}  (exists, use --force to overwrite)")
                skipped += 1
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(strip_fence(content), encoding="utf-8")
            print(f"WROTE    {clean}")
            wrote += 1
    print(f"done: {wrote} written, {skipped} skipped, {refused} refused")
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
