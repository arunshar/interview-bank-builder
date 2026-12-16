"""Tests for unpack_files.py. Run with: python3 -m unittest discover -s perplexity -v"""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("unpack_files", HERE / "unpack_files.py")
uf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(uf)

REPLY = """Here is the first group.

=== FILE: coding/a001_busiest_window/question.md ===
# a001: Busiest window

Some text with a fence:

```python
print("hi")
```
=== END FILE ===

=== FILE: coding/a001_busiest_window/solution.py ===
```python
def f():
    return 1
```
=== END FILE ===

=== FILE: catalog.json ===
[]
=== END FILE ===
"""


class TestUnpack(unittest.TestCase):
    def test_parse_blocks(self):
        files = uf.parse(REPLY)
        self.assertEqual([p for p, _ in files],
                         ["coding/a001_busiest_window/question.md", "coding/a001_busiest_window/solution.py",
                          "catalog.json"])
        self.assertIn('print("hi")', files[0][1])

    def test_safe_path(self):
        ok = uf.safe_path
        self.assertEqual(ok("coding/a001_x/question.md"), "coding/a001_x/question.md")
        self.assertEqual(ok("process.md"), "process.md")
        for bad in ["/etc/passwd", "../x.md", "coding/../../x", "C:/x", "notes.md", "tools/make_exercises.py",
                    "coding//x", "", ".cursor/rules/00.mdc"]:
            self.assertIsNone(ok(bad), bad)

    def test_strip_fence_only_when_it_wraps_the_whole_file(self):
        self.assertEqual(uf.strip_fence("```python\nx = 1\n```\n"), "x = 1\n")
        inner = "text\n```python\nx = 1\n```\nmore\n"
        self.assertEqual(uf.strip_fence(inner), inner)

    def test_unterminated_block_is_dropped(self):
        self.assertEqual(uf.parse("=== FILE: coding/a/q.md ===\nhalf\n"), [])

    def test_end_to_end_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            bank = Path(d) / "bank"
            bank.mkdir()
            reply = Path(d) / "r.md"
            reply.write_text(REPLY, encoding="utf-8")
            self.assertEqual(uf.main(["x", "--bank", str(bank), str(reply)]), 0)
            sol = bank / "coding/a001_busiest_window/solution.py"
            self.assertEqual(sol.read_text(), "def f():\n    return 1\n")
            sol.write_text("mine\n")
            self.assertEqual(uf.main(["x", "--bank", str(bank), str(reply)]), 0)
            self.assertEqual(sol.read_text(), "mine\n")
            uf.main(["x", "--bank", str(bank), "--force", str(reply)])
            self.assertEqual(sol.read_text(), "def f():\n    return 1\n")

    def test_refused_path_returns_nonzero_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            bank = Path(d) / "bank"
            bank.mkdir()
            reply = Path(d) / "r.md"
            reply.write_text("=== FILE: ../evil.md ===\nx\n=== END FILE ===\n", encoding="utf-8")
            self.assertEqual(uf.main(["x", "--bank", str(bank), str(reply)]), 1)
            self.assertFalse((Path(d) / "evil.md").exists())


if __name__ == "__main__":
    unittest.main()
