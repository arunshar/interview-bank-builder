"""Tests for the kit: scaffold, practice log, catalog merge, blank stubs and the example bank.

Standard library only. Run with: python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
EXAMPLE = KIT / "examples" / "example-bank"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(*args, cwd=None):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True)


class ScaffoldTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def scaffold(self, *extra, dest=None):
        dest = dest or self.tmp / "acme-interview-bank"
        return run(KIT / "scaffold.py", "--company", "Acme Labs", "--slug", "acme", "--prefix", "a",
                   "--dest", dest, "--source", "Test source.", *extra), dest

    def test_fills_every_placeholder(self):
        r, dest = self.scaffold("--candidate", "Sam")
        self.assertEqual(r.returncode, 0, r.stderr)
        for p in dest.rglob("*"):
            if p.is_file() and ".git" not in p.parts:
                self.assertNotIn("{{", p.read_text(encoding="utf-8", errors="ignore"), p)
        rails = (dest / ".cursor/rules/00-bank-rails.mdc").read_text()
        self.assertIn("Sam's PRIVATE Acme Labs interview question bank", rails)
        self.assertIn("a001", (dest / "README.md").read_text())

    def test_default_candidate_is_capitalized_at_sentence_start(self):
        r, dest = self.scaffold()
        self.assertEqual(r.returncode, 0, r.stderr)
        rule = (dest / ".cursor/rules/10-interviewer.mdc").read_text()
        self.assertIn("The candidate practices", rule)
        self.assertNotIn("\nthe candidate practices", rule)

    def test_refuses_an_existing_folder(self):
        dest = self.tmp / "taken"
        dest.mkdir()
        r, _ = self.scaffold(dest=dest)
        self.assertNotEqual(r.returncode, 0)

    def test_refuses_a_bad_prefix(self):
        r = run(KIT / "scaffold.py", "--company", "A", "--prefix", "ab", "--dest", self.tmp / "x", "--source", "s")
        self.assertNotEqual(r.returncode, 0)

    def test_new_bank_passes_gates_when_empty(self):
        r, dest = self.scaffold()
        g = run(dest / "tools" / "check_gates.py", cwd=dest)
        self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
        self.assertIn("no coding questions yet", g.stdout)
        for args in (("run_tests.py",), ("run_tests.py", "--target", "exercise"), ("tools/make_exercises.py",)):
            r = run(dest / args[0], *args[1:], cwd=dest)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("no questions yet", r.stdout)

    def test_lowercase_candidate_changes_only_the_placeholder(self):
        for name in ("fr", "re", "de", "al"):
            r, dest = self.scaffold("--candidate", name, dest=self.tmp / f"bank-{name}")
            self.assertEqual(r.returncode, 0, r.stderr)
            make = (dest / "Makefile").read_text()
            self.assertIn("\nreview:", make)
            self.assertIn("\nreset:", make)
            self.assertIn("from __future__", (dest / "conftest.py").read_text())
            self.assertIn("alwaysApply: true", (dest / ".cursor/rules/10-interviewer.mdc").read_text())
            rule = (dest / ".cursor/rules/10-interviewer.mdc").read_text()
            self.assertIn(f"\n{name[0].upper()}{name[1:]} practices", rule)
            g = run(dest / "tools" / "check_gates.py", cwd=dest)
            self.assertEqual(g.returncode, 0, g.stdout + g.stderr)

    def test_refuses_a_bad_slug(self):
        r = run(KIT / "scaffold.py", "--company", "A", "--prefix", "a", "--slug", 'a"b', "--dest",
                self.tmp / "bad-slug", "--source", "s")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.tmp / "bad-slug").exists())

    def test_a_failed_fill_leaves_no_folder(self):
        r, dest = self.scaffold("--candidate", "{{oops}}")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("placeholders left", r.stderr)
        self.assertFalse(dest.exists())


class WorkflowScriptTests(unittest.TestCase):
    @unittest.skipIf(shutil.which("node") is None, "node is not installed")
    def test_workflow_scripts_parse(self):
        # The Workflow tool runs each script as an async function body with these globals, so
        # plain `node --check` would reject the top-level return and await.
        check = ('const s=require("fs").readFileSync(process.argv[1],"utf8").replace(/^export const meta/m,'
                 '"const meta"); new (Object.getPrototypeOf(async function(){}).constructor)'
                 '("args","agent","parallel","pipeline","phase","log",s)')
        scripts = sorted((KIT / "workflows").glob("*.js"))
        self.assertTrue(scripts)
        for path in scripts:
            r = subprocess.run(["node", "-e", check, str(path)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{path.name}: {r.stderr}")


class PracticeLogTests(unittest.TestCase):
    def setUp(self):
        self.mod = load(KIT / "template" / "tools" / "practice_log.py", "practice_log_under_test")

    def test_policy(self):
        d = date(2027, 1, 1)
        ns = self.mod.next_state
        self.assertEqual(ns(1, "pass", d), (2, date(2027, 1, 4)))
        self.assertEqual(ns(4, "pass", d), (4, date(2027, 1, 15)))
        self.assertEqual(ns(3, "slow", d), (3, date(2027, 1, 4)))
        self.assertEqual(ns(1, "slow", d), (1, date(2027, 1, 2)))
        self.assertEqual(ns(4, "fail", d), (1, date(2027, 1, 2)))

    def test_replay_and_due_order(self):
        rows = [{"date": "2027-01-01", "id": "a001", "result": "pass", "minutes": "20"},
                {"date": "2027-01-02", "id": "a002", "result": "fail", "minutes": "40"}]
        state = self.mod.replay(rows)
        self.assertEqual(state["a001"][0], 2)
        catalog = [{"id": "a001", "title": "one", "mentions": 1}, {"id": "a002", "title": "two", "mentions": 1},
                   {"id": "a003", "title": "three", "mentions": 1}, {"id": "a004", "title": "four", "mentions": 5}]
        due = [x["id"] for x in self.mod.due_list(catalog, state, date(2027, 1, 3))]
        self.assertEqual(due, ["a004", "a003", "a002"])

    def write_log(self, text: str, encoding: str = "utf-8") -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        path = tmp / "log.csv"
        path.write_text(text, encoding=encoding)
        return path

    def test_bad_dates_are_reported_with_the_line(self):
        for bad in ("2027-13-01", "20270105"):
            path = self.write_log(f"date,id,result,minutes\n{bad},a001,pass,20\n")
            with self.assertRaises(SystemExit) as cm:
                self.mod.read_log(path)
            self.assertIn("line 2: date must be YYYY-MM-DD", str(cm.exception))

    def test_bom_and_spaces_are_accepted(self):
        path = self.write_log("date,id,result,minutes\n2027-01-02, a001 ,pass,20\n2027-01-01,a001,fail,30\n",
                              encoding="utf-8-sig")
        state = self.mod.replay(self.mod.read_log(path))
        self.assertEqual(list(state), ["a001"])
        self.assertEqual(state["a001"][0], 2)

    def test_minutes_must_be_finite(self):
        for bad in ("nan", "inf"):
            r = run(KIT / "template" / "tools" / "practice_log.py", "log", "a001", "pass", bad)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("finite", r.stderr)


class CatalogMergeTests(unittest.TestCase):
    def test_append_update_and_keep(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        bank = tmp / "bank"
        shutil.copytree(EXAMPLE, bank, ignore=shutil.ignore_patterns("__pycache__", "attempts"))
        (bank / "coding" / "x003_new_one").mkdir()  # make_index.py fails for a catalog id with no folder
        result = {"items": [
            {"id": "x001", "slug": "renamed_by_merge", "kind": "coding", "title": "Busiest window, extended",
             "topic": "C02", "mentions": 2, "record_file": "r", "files": []},
            {"id": "x003", "slug": "new_one", "kind": "coding", "title": "New", "topic": "C01", "mentions": 1,
             "record_file": "r", "files": []}],
            "solved": [{"id": "x001", "folder": "f", "status": "failed", "one_line": ""},
                       {"id": "x003", "folder": "f", "status": "done", "one_line": "hash it"}]}
        rf = tmp / "result.json"
        rf.write_text(json.dumps(result))
        r = run(KIT / "tools" / "catalog_from_result.py", rf, bank)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        cat = {x["id"]: x for x in json.loads((bank / "catalog.json").read_text())}
        self.assertEqual(cat["x001"]["slug"], "busiest_window")
        self.assertEqual(cat["x001"]["title"], "Busiest window, extended")
        self.assertTrue(cat["x001"]["one_line"])
        self.assertEqual(cat["x003"]["one_line"], "hash it")
        self.assertEqual([x["id"] for x in json.loads((bank / "catalog.json").read_text())], ["x001", "x002", "x003"])


class ExampleBankTests(unittest.TestCase):
    def test_gates_pass(self):
        r = run(EXAMPLE / "tools" / "check_gates.py", cwd=EXAMPLE)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("all gates pass", r.stdout)

    def test_blank_exercise_hides_the_method(self):
        text = (EXAMPLE / "coding" / "x001_busiest_window" / "exercise.py").read_text()
        for word in ("sorted", "deque(", "two pointer", "right ="):
            self.assertNotIn(word, text)

    def copy_example(self) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        bank = tmp / "bank"
        shutil.copytree(EXAMPLE, bank, ignore=shutil.ignore_patterns("__pycache__", "attempts"))
        return bank

    def test_reset_reproduces_the_committed_blank(self):
        bank = self.copy_example()
        path = bank / "coding" / "x001_busiest_window" / "exercise.py"
        before = (EXAMPLE / "coding" / "x001_busiest_window" / "exercise.py").read_text()
        path.write_text("# an attempt\n")
        r = run(bank / "tools" / "make_exercises.py", "x001", cwd=bank)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(path.read_text(), before)

    def test_a_solved_exercise_does_not_fail_the_gates(self):
        bank = self.copy_example()
        folder = bank / "coding" / "x001_busiest_window"
        shutil.copy(folder / "solution.py", folder / "exercise.py")
        r = run(bank / "tools" / "check_gates.py", cwd=bank)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("GATE NOTE  x001_busiest_window", r.stdout)
        self.assertIn("all gates pass", r.stdout)


class TemplateHygieneTests(unittest.TestCase):
    def test_template_tools_match_the_example_bank(self):
        for rel in ("bankkit.py", "conftest.py", "run_tests.py", "tools/check_gates.py", "tools/practice_log.py",
                    "tools/make_index.py", "tools/catalog_from_result.py", "tools/make_exercises.py"):
            t = (KIT / "template" / rel).read_text().replace("{{P}}", "x").replace("{{SLUG}}", "example")
            self.assertEqual(t, (EXAMPLE / rel).read_text(), rel)
        self.assertEqual((KIT / "tools" / "catalog_from_result.py").read_text(),
                         (KIT / "template" / "tools" / "catalog_from_result.py").read_text())


if __name__ == "__main__":
    unittest.main()
