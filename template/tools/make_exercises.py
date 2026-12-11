#!/usr/bin/env python3
"""Generate a blank exercise.py for each coding folder from its solution.py.

  python3 tools/make_exercises.py            regenerate every exercise.py
  python3 tools/make_exercises.py {{P}}001       regenerate only {{P}}001 (a reset). An id that
                                             matches more than one folder is refused.

The blank file keeps what an interviewer would hand you: the public signatures that
test_solution.py or question.md name, the input data types the tests build
(dataclasses, exceptions, plain node classes), type aliases, public constants, and the
test-input builders (import-time fixtures plus the TEST_BUILDERS list), unchanged.

These parts are removed because they would give the approach away:
- every function and method body, which becomes `raise NotImplementedError`
- private helpers, private classes, private constants and private methods, unless the
  tests use them or a kept signature needs them
- public helpers that neither the tests nor question.md name
- imports that the kept code does not use (so `heapq` or `bisect` gives no hint)
- docstrings, except a "Variant 2" style label and a plain "Return ..." contract
  sentence that names no technique, data structure or complexity

The title comes from question.md, so the file shows nothing beyond the question.
Comments and the `if __name__ == "__main__"` block are dropped.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_METHODS = {"__init__", "__repr__", "__eq__", "__hash__", "__lt__", "__le__", "__gt__",
                "__ge__", "__iter__", "__len__", "__post_init__", "__str__"}
WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
LABEL = re.compile(r"^(Base problem|Extra follow-up|Follow-up(?: \d+)?|Variant(?: [0-9A-Z]+(?: and \d+)?)?"
                   r"|Part \d+|Warm-up|Alternative)\s*[:.]\s*")
# A contract sentence is dropped when it names any of these, because they describe how to solve it.
TECHNIQUE = re.compile(
    r"O\(|\bDP\b|dynamic program|memo|\bDFS\b|\bBFS\b|depth-first|breadth-first|order\b|stack|queue|heap"
    r"|trie|tree\b|segment|fenwick|indexed|union|\bDSU\b|compression|sweep|pointer|window|binary|bisect"
    r"|greedy|topolog|kahn|hash|rolling|rabin|karp|\bLIS\b|patience|monoton|prefix|suffix|bitset|bitmask"
    r"|backtrack|recurs|iterativ|explicit|linear|one pass|single pass|dijkstra|bellman|floyd|warshall"
    r"|kruskal|prim\b|reroot|re-root|\bLCA\b|lifting|quickselect|reservoir|bucket|sort|kmp|manacher"
    r"|closed form|matrix|offline|lazy|cache|precompute|time\b|space\b|cost|scan|walk|search|merge"
    r"|deque|linked|buffer|\bdist",
    re.IGNORECASE)


def is_private(name: str) -> bool:
    return name.startswith("_") and not (name.startswith("__") and name.endswith("__"))


def safe_doc(node, keep_contract: bool = True) -> str | None:
    """Return the label and contract part of a docstring that is safe to show, or None."""
    doc = ast.get_docstring(node, clean=True)
    if not doc:
        return None
    text = " ".join(doc.split())
    label = ""
    m = LABEL.match(text)
    if m:
        label = m.group(1)
        text = text[m.end():]
    sentence = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0].strip()
    contract = (keep_contract and sentence.lower().startswith(("return ", "raise "))
                and not TECHNIQUE.search(sentence))
    if label and contract:
        return f"{label}: {sentence}"
    if label:
        return f"{label}."
    return sentence if contract else None


def doc_expr(text: str | None) -> list[ast.stmt]:
    return [ast.Expr(ast.Constant(text))] if text else []


def stub_body(node) -> list[ast.stmt]:
    raise_stmt = ast.Raise(ast.Call(ast.Name("NotImplementedError"), [ast.Constant("write this")], []), None)
    return doc_expr(safe_doc(node)) + [raise_stmt]


def is_data_class(cls: ast.ClassDef) -> bool:
    """A class the tests build as input: a dataclass, an exception, an enum, a tuple type,
    or a class whose only methods are plumbing such as __init__ and __repr__."""
    for d in cls.decorator_list:
        name = ast.unparse(d)
        if name.startswith("dataclass") or name.startswith("dataclasses.dataclass"):
            return not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                           and n.name not in DATA_METHODS for n in cls.body)
    bases = {ast.unparse(b).split(".")[-1] for b in cls.bases}
    if bases & {"Exception", "ValueError", "KeyError", "RuntimeError",
                 "Enum", "IntEnum", "NamedTuple", "TypedDict"}:
        return True
    methods = [n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    return (bool(methods) and all(m.name in DATA_METHODS for m in methods)
            and not cls.name.endswith(("Solver", "System", "Store", "Router")))


def defined_names(tree: ast.Module) -> set[str]:
    return {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def calls_local(node, local: set[str]) -> bool:
    return any(isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in local
               for c in ast.walk(node))


def is_main_guard(node) -> bool:
    return isinstance(node, ast.If) and "__name__" in ast.unparse(node.test)


def bound_names(node) -> list[str]:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [node.name]
    if isinstance(node, ast.Assign):
        return [n.id for t in node.targets for n in ast.walk(t) if isinstance(n, ast.Name)]
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id]
    if hasattr(ast, "TypeAlias") and isinstance(node, ast.TypeAlias):
        return [node.name.id]
    return []


def used_names(node) -> set[str]:
    """Names a node needs at import time or in its signature, including string annotations."""
    names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
    for c in ast.walk(node):
        if isinstance(c, ast.Constant) and isinstance(c.value, str):
            names |= set(WORD.findall(c.value))
    return names


# Test-input builders that the tests call inside test methods or setUp, where the import-time
# scan below cannot see them. They are plumbing, not part of the question, so they stay unchanged.
TEST_BUILDERS: dict[str, set[str]] = {
    # "{{P}}015": {"build_tree"},  # id prefix -> builders that tests call inside methods
}

# Names the builder warning flagged that a review judged to be part of the answer.
# They stay stubbed, and the warning no longer reports them.
REVIEWED_ANSWERS: dict[str, set[str]] = {
    # "{{P}}003": {"find_order"},  # id prefix -> names reviewed as part of the answer
}


def fixture_helpers(tree: ast.Module, test_src: str, folder_name: str = "") -> set[str]:
    """Functions the test file calls at import time to build fixtures, the listed test-input
    builders, and what they call.

    These are input plumbing (for example a grid parser), so they stay unchanged."""
    local = defined_names(tree)
    test = ast.parse(test_src)
    seeds: set[str] = set(TEST_BUILDERS.get(folder_name[:4], set())) & local
    import_time: list[ast.stmt] = []
    for node in test.body:
        if isinstance(node, ast.ClassDef):  # class-level statements also run at import time
            import_time.extend(n for n in node.body
                               if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
        elif not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            import_time.append(node)
    for node in import_time:
        for c in ast.walk(node):
            if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in local:
                seeds.add(c.func.id)
    bodies = {n.name: n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    keep, todo = set(), list(seeds)
    while todo:
        name = todo.pop()
        if name in keep or name not in bodies:
            continue
        keep.add(name)
        todo.extend(c.func.id for c in ast.walk(bodies[name])
                    if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in local)
    return keep


def method_builders(tree: ast.Module, test_src: str) -> set[str]:
    """Public functions of solution.py that a test method calls to build an input for another call.

    An example is `tree_height(build_tree([1, 2]))`, or `root = build_tree(...)` followed by
    `tree_height(root)`. A blank exercise stubs such a builder unless TEST_BUILDERS lists it, and
    then every test fails even when the exercise is solved. The gates cannot see that, so
    main() and check_gates.py print these names as a warning."""
    local = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    found: set[str] = set()
    for fn in ast.walk(ast.parse(test_src)):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        built: dict[str, str] = {}
        for node in ast.walk(fn):
            if (isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                    and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name)
                    and node.value.func.id in local):
                built[node.targets[0].id] = node.value.func.id
        for c in ast.walk(fn):
            if not isinstance(c, ast.Call):
                continue
            consumer = c.func.id if isinstance(c.func, ast.Name) else None
            is_consumer = consumer in local or (
                isinstance(c.func, ast.Attribute) and not (isinstance(c.func.value, ast.Name)
                                                           and c.func.value.id == "self"))
            if not is_consumer:
                continue
            for arg in list(c.args) + [k.value for k in c.keywords]:
                if isinstance(arg, ast.Call) and isinstance(arg.func, ast.Name) and arg.func.id in local:
                    name = arg.func.id
                elif isinstance(arg, ast.Name) and arg.id in built:
                    name = built[arg.id]
                else:
                    continue
                if name != consumer:
                    found.add(name)
    return found


def builder_warnings(folder: Path) -> list[str]:
    """Builders that test methods call but that the blank exercise stubs (see method_builders)."""
    sol, test = folder / "solution.py", folder / "test_solution.py"
    if not (sol.exists() and test.exists()):
        return []
    tree = ast.parse(sol.read_text(encoding="utf-8"))
    test_src = test.read_text(encoding="utf-8")
    kept = fixture_helpers(tree, test_src, folder.name)
    reviewed = REVIEWED_ANSWERS.get(folder.name[:4], set())
    return sorted(method_builders(tree, test_src) - kept - reviewed)


def blank_class(node: ast.ClassDef, local: set[str], wanted: set[str]) -> ast.ClassDef:
    """Stub every method, and drop private methods that neither the tests nor the class need."""
    items = []
    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            item.body = stub_body(item)
            items.append(item)
        elif isinstance(item, (ast.AnnAssign, ast.Assign)) and not calls_local(item, local):
            if not any(is_private(n) and n not in wanted for n in bound_names(item)):
                items.append(item)
    methods = {i.name for i in items if isinstance(i, (ast.FunctionDef, ast.AsyncFunctionDef))}
    keep = {m for m in methods if not is_private(m) or m in wanted}
    while True:
        need = set()
        for i in items:
            if not isinstance(i, (ast.FunctionDef, ast.AsyncFunctionDef)) or i.name in keep:
                need |= used_names(i) & methods
        if need <= keep:
            break
        keep |= need
    body = [i for i in items if not isinstance(i, (ast.FunctionDef, ast.AsyncFunctionDef)) or i.name in keep]
    node.body = doc_expr(safe_doc(node, keep_contract=False)) + body or [ast.Pass()]
    return node


def transform(src: str, folder_name: str, test_src: str = "", question_src: str = "") -> str:
    tree = ast.parse(src)
    local = defined_names(tree)
    fixtures = fixture_helpers(tree, test_src, folder_name) if test_src else set()
    wanted = set(WORD.findall(test_src)) | set(WORD.findall(question_src))
    imports: list[ast.stmt] = []
    nodes: list[ast.stmt] = []
    for i, node in enumerate(tree.body):
        if i == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            continue  # module docstring, replaced below
        if is_main_guard(node):
            continue
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            imports.append(node)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name not in fixtures:
                node.body = stub_body(node)
            nodes.append(node)
        elif isinstance(node, ast.ClassDef):
            if is_data_class(node):
                doc = ast.get_docstring(node, clean=True)
                rest = node.body[1:] if doc else node.body
                node.body = doc_expr(doc.strip().splitlines()[0] if doc else None) + rest or [ast.Pass()]
                nodes.append(node)
            else:
                nodes.append(blank_class(node, local, wanted))
        elif bound_names(node) and not calls_local(node, local) and "__all__" not in bound_names(node):
            nodes.append(node)

    # Keep the names the tests or question.md use, public constants and aliases, and the
    # fixture helpers. Then add whatever those kept nodes need to import cleanly.
    def is_seed(node) -> bool:
        names = bound_names(node)
        if any(n in wanted or n in fixtures for n in names):
            return True
        is_value = not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        return is_value and all(not is_private(n) for n in names) and not any(
            isinstance(c, ast.Lambda) for c in ast.walk(node))

    binders: dict[str, list[int]] = {}
    for idx, node in enumerate(nodes):
        for n in bound_names(node):
            binders.setdefault(n, []).append(idx)
    keep = {idx for idx, node in enumerate(nodes) if is_seed(node)}
    todo = list(keep)
    while todo:
        idx = todo.pop()
        for name in used_names(nodes[idx]) - set(bound_names(nodes[idx])):
            for j in binders.get(name, []):
                if j not in keep:
                    keep.add(j)
                    todo.append(j)
    out = [node for idx, node in enumerate(nodes) if idx in keep]

    used = set().union(*(used_names(n) for n in out)) if out else set()
    for node in imports:
        if isinstance(node, ast.ImportFrom) and node.module == "__future__":
            continue
        node.names = [a for a in node.names if (a.asname or a.name).split(".")[0] in used]
    imports = [n for n in imports if n.names]

    q_title = next((ln[2:].strip() for ln in question_src.splitlines() if ln.startswith("# ")), "")
    title = q_title or (ast.get_docstring(tree, clean=True) or folder_name).strip().splitlines()[0]
    header = (
        f'"""Blank exercise: {title}\n\n'
        f"Read question.md in this folder for the full problem. Implement the API below.\n"
        f"Run the tests:   make test D={folder_name[:4]}\n"
        f"Reset the file:  make reset D={folder_name[:4]}\n"
        f'Do not open solution.md or solution.py until you have made a timed attempt.\n"""\n'
    )
    body = ast.unparse(ast.Module(body=imports + out, type_ignores=[]))
    return header + "\n" + body + "\n"


def blank_for(folder: Path) -> str:
    """Return the blank exercise.py text that this tool writes for `folder`."""
    src = (folder / "solution.py").read_text(encoding="utf-8")
    test_src = (folder / "test_solution.py").read_text(encoding="utf-8")
    question = folder / "question.md"
    q_src = question.read_text(encoding="utf-8") if question.exists() else ""
    return transform(src, folder.name, test_src, q_src)


def main(argv: list[str]) -> int:
    prefix = argv[1] if len(argv) > 1 else ""
    coding = ROOT / "coding"
    folders = sorted(p for p in coding.iterdir() if p.is_dir() and p.name.startswith(prefix)) if coding.is_dir() else []
    if not prefix and not folders:
        print("coding/ has no questions yet. Build the bank first (see docs/TUTORIAL.md in interview-bank-builder).")
        return 0
    if not folders:
        print(f"no coding folder starts with {prefix!r}. Use an id such as {{P}}001.")
        return 1
    if prefix and len(folders) > 1:
        # A reset overwrites your work, so a short prefix such as g01 must not hit ten folders.
        print(f"{prefix!r} matches {len(folders)} folders ({', '.join(p.name[:4] for p in folders[:5])}"
              f"{', ...' if len(folders) > 5 else ''}). Give one full id such as {{P}}001, or no id for all.")
        return 2
    for folder in folders:
        (folder / "exercise.py").write_text(blank_for(folder), encoding="utf-8")
    print(f"wrote exercise.py in {len(folders)} folder(s)")
    for folder in folders:
        names = builder_warnings(folder)
        if names:
            print(f"WARNING  {folder.name}: the tests build inputs with {', '.join(names)}, which the blank "
                  f"stubs. If that is a test-input builder, add \"{folder.name[:4]}\": {set(names)!r} to "
                  "TEST_BUILDERS in tools/make_exercises.py and rerun.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
