#!/usr/bin/env python3
"""Create a new company interview bank from template/. Standard library only.

  python3 scaffold.py --company Acme --slug acme --prefix a --dest ~/code/acme-interview-bank \
      --candidate "Sam" --source "These questions come from my own interview notes."

It copies template/, fills {{COMPANY}}, {{SLUG}}, {{P}}, {{SOURCE}}, {{CANDIDATE}} and {{RESUME}}, creates the
coding/, design/, ml/ and behavioral/ folders, and runs `git init -b main`. It never
creates a GitHub repo and never pushes. The destination must not exist.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
TEMPLATE = KIT / "template"
TEXT_SUFFIXES = {".py", ".md", ".mdc", ".json", ".toml", ".txt", ""}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--company", required=True, help="display name, such as Acme")
    ap.add_argument("--prefix", required=True, help="one lowercase letter for question ids, such as a")
    ap.add_argument("--dest", required=True, type=Path)
    ap.add_argument("--source", required=True, help="one or two sentences on where the screenshots came from")
    ap.add_argument("--slug", default=None, help="defaults to the lowercase company name")
    ap.add_argument("--candidate", default="the candidate", help="whose bank this is, used in the rules")
    ap.add_argument("--resume", default="profile/resume.md",
                    help="the facts file that answers about the candidate may use (default: profile/resume.md in the bank)")
    a = ap.parse_args(argv[1:])
    if not re.fullmatch(r"[a-z]", a.prefix):
        raise SystemExit("--prefix must be one lowercase letter")
    slug = a.slug or re.sub(r"[^a-z0-9]+", "-", a.company.lower()).strip("-")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise SystemExit("--slug must be lowercase letters, digits and hyphens")
    dest = a.dest.expanduser().resolve()
    if dest.exists():
        raise SystemExit(f"{dest} already exists. Pick a new folder.")
    shutil.copytree(TEMPLATE, dest, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    try:
        fill(dest, a, slug)
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)  # never leave a half-filled bank behind
        raise
    print(f"created {dest} for {a.company} (ids {a.prefix}001, {a.prefix}002, ...)")
    print("next: fill in profile/resume.md, then follow docs/TUTORIAL.md (or the interview-bank-builder skill) "
          "and run `make gates`")
    return 0


def fill(dest: Path, a: argparse.Namespace, slug: str) -> None:
    """Fill the placeholders in every text file of `dest`, then create the folders and the git repo."""
    name = a.candidate.strip()
    # A lowercase name such as "the candidate" needs a capital at a sentence start. Only the
    # placeholder itself is capitalized, so no other word in the template can change.
    cap = name[:1].upper() + name[1:]
    values = {"{{COMPANY}}": a.company, "{{SLUG}}": slug, "{{P}}": a.prefix, "{{SOURCE}}": a.source.strip(),
              "{{CANDIDATE}}": name, "{{RESUME}}": a.resume.strip()}
    for path in dest.rglob("*"):
        if path.is_file() and (path.suffix in TEXT_SUFFIXES or path.name in {"Makefile", ".gitignore", ".cursorindexingignore"}):
            text = path.read_text(encoding="utf-8")
            text = re.sub(r"(^|(?<=[.!?:] )|(?<=\*\* ))\{\{CANDIDATE\}\}", lambda m: cap, text, flags=re.M)
            for key, value in values.items():
                text = text.replace(key, value)
            path.write_text(text, encoding="utf-8")
    left = [str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file() and "{{" in p.read_text(encoding="utf-8", errors="ignore")]
    if left:
        raise SystemExit("placeholders left in: " + ", ".join(left))
    for sub in ("coding", "design", "ml", "behavioral"):
        (dest / sub).mkdir(exist_ok=True)
        (dest / sub / ".gitkeep").touch()
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=dest, check=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
