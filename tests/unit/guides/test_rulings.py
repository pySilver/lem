"""The guards of the owner's rulings that left his list.

docs/rulings/history.md holds what left the list, each line with what keeps it now: a test, which
must exist, so that a renamed or removed test fails here and the rule does not drift; or one place,
which must exist.
"""

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HISTORY = ROOT / "docs/rulings/history.md"
HELD, KEPT = "Held by a test or by the code", "Kept in one place"
DATE = r"\d{4}-\d{2}-\d{2}"
DAY = re.compile(rf"\((?P<decided>decided\s+)?{DATE}(?:(?:,\s+|\s+and\s+){DATE})*\)$")
CODE = re.compile(r"`([^`]+)`")
PATH = re.compile(r"[^/\s:@*][^\s:@*]*/[^\s:@*]+")
# A test of any level, by its file and its function: tests/unit/guides/test_site.py::test_x.
TEST = re.compile(r"tests/(?P<file>[\w/]+\.py)::(?:(?P<cls>\w+)\.)?(?P<name>test_\w+)")
SOURCE = re.compile(r"(?P<file>(?:src|skills)/\S+\.py): (?P<name>\w+)")


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def parts(path: Path) -> list[tuple[str | None, list[str]]]:
    """Each bullet of a file as its lines, with the `##` heading it stands under."""
    found: list[tuple[str | None, list[str]]] = []
    heading = None
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.startswith("## "):
            heading = line[3:]
        elif line.startswith("- "):
            found.append((heading, [line]))
        elif line.startswith("  ") and found and line.strip():
            found[-1][1].append(line)
    return found


def defined(path: Path, name: str, cls: str | None = None) -> bool:
    """Whether a Python file defines the function NAME (in the class CLS when one is given), or
    a module-level NAME."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    scopes: list[ast.AST] = (
        [
            node
            for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == cls
        ]
        if cls
        else [tree]
    )
    for scope in scopes:
        nodes = ast.walk(scope) if cls is None else iter(getattr(scope, "body", []))
        for node in nodes:
            if (
                isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
                and node.name == name
            ):
                return True
            if cls is None and isinstance(node, ast.Assign | ast.AnnAssign):
                targets = (
                    node.targets if isinstance(node, ast.Assign) else [node.target]
                )
                if any(isinstance(one, ast.Name) and one.id == name for one in targets):
                    return True
    return False


def history_lines(heading: str) -> list[str]:
    assert HISTORY.is_file(), f"{HISTORY.relative_to(ROOT)} does not exist"
    found = [
        flat(" ".join(lines)) for under, lines in parts(HISTORY) if under == heading
    ]
    assert found, f'the history has no line under "{heading}"'
    return found


def test_each_rule_a_test_holds_names_a_guard_that_exists() -> None:
    for line in history_lines(HELD):
        assert DAY.search(line), f"no day: {line[:80]}"
        guards = [
            span
            for span in CODE.findall(line)
            if TEST.fullmatch(span) or SOURCE.fullmatch(span)
        ]
        assert guards, f"no guard named: {line[:80]}"
        for guard in guards:
            if found := TEST.fullmatch(guard):
                path = ROOT / "tests" / found["file"]
                assert path.is_file() and defined(path, found["name"], found["cls"]), (
                    guard
                )
            elif found := SOURCE.fullmatch(guard):
                path = ROOT / found["file"]
                assert path.is_file() and defined(path, found["name"]), guard


def test_each_rule_kept_in_one_place_names_a_path_that_exists() -> None:
    for line in history_lines(KEPT):
        assert DAY.search(line), f"no day: {line[:80]}"
        paths = [
            span
            for span in CODE.findall(line)
            if PATH.fullmatch(span) or span in {"AGENTS.md", "README.md"}
        ]
        assert paths, f"no place named: {line[:80]}"
        missing = [path for path in paths if not (ROOT / path).exists()]
        assert missing == [], line[:80]
