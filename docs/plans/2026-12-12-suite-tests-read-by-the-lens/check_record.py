"""The check of the read's record: one line in `record/*.tsv` for each test the suite added.

`inventory.tsv` beside this file holds the 191 test functions that the suite's commit 887ac9dae
added to `tests/`, and `before.tsv` the 700 of its parent, the tests this read does not judge.
`after.tsv` holds the tests that a later merge of `main` added to a file of the suite and that the
owner asked the read to judge too (decision 20 of the task); the check reads them as it reads the
lines of `inventory.tsv`.
Both are lists of `inventory.py list` of the lens task's folder,
`docs/plans/2026-12-11-tests-cut-to-breaks-worth-catching/`, which this check loads by its path
and does not copy.

A line of a record file is a test's id as `inventory.py list` writes it, a tab, and its verdict,
in one of the forms of the plan's chart. A `kept:` verdict may carry more words after its form:

- `kept: guard of history.md`
- `kept: two-release rule`
- `kept: main screen NAME`
- `kept: the one case of level NAME`, NAME a level of `tests/levels.py`
- `kept: topic N, WHAT`, N a topic of `flow.topics` in `.lem/settings.toml`
- `kept: no break run, WHAT`: the read cut it for no topic after a read alone, with no break
  run, and it came back on the owner's repair after review 8
- `removed: WHAT, no topic`
- `removed: red on the clean branch, CAUSE`
- `removed: by main in COMMIT, WHAT`: a merge of `main` that the branch was rebased onto took
  the test out or wrote it again under another name, so the read keeps or cuts nothing of it
- `removed: the same break as TEST (BREAK)`, with one `; TEST (BREAK)` more for each further
  break of the case: each TEST a test the record keeps, or a test of `before.tsv` that the
  branch's `tests/` still holds, and each BREAK the words of one break, which may hold
  parentheses of their own as long as they close.

It names each problem on a line of its own and exits 1: a test of `inventory.tsv` with no line
or with two; a line that is no id and verdict, or whose id neither list holds; a
verdict of no form above, or that names a level or a topic that does not exist; a TEST of a
`the same break as` that is neither kept nor a test of `before.tsv` on the branch; a kept test
that the branch's `tests/` does not hold, or a removed one that it still holds. It reads only the
ids of the two lists: a test that the branch holds and neither list does (one that a later merge
adds to `main`) is no concern of the read. The branch's tests are read by the AST walk of
`inventory.py`. With no problem it prints the counts of each form and exits 0. Run from the
checkout's root: `.venv/bin/python -I -B PATH/check_record.py`.
"""

import importlib.util
import re
import sys
import tomllib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from types import ModuleType

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LENS = HERE.parent / "2026-12-11-tests-cut-to-breaks-worth-catching"
INVENTORY = HERE / "inventory.tsv"
AFTER = HERE / "after.tsv"
BEFORE = HERE / "before.tsv"
RECORD = HERE / "record"
SETTINGS = ROOT / ".lem" / "settings.toml"
# A record line's fields: the test's id and its verdict.
FIELDS = 2
# The levels of `tests/levels.py` that have cases: `full` and `landing` run the others.
LEVELS = (
    "gates",
    "unit",
    "model",
    "histories",
    "contract",
    "journeys",
    "hooks",
    "browser",
    "release",
)
# Each form of the chart by the name its count is printed under.
KEPT_FORMS = (
    ("kept: guard of history.md", re.compile(r"kept: guard of history\.md(?:\b.*)?")),
    ("kept: two-release rule", re.compile(r"kept: two-release rule(?:\b.*)?")),
    ("kept: main screen", re.compile(r"kept: main screen \S.*")),
    (
        "kept: the one case of a level",
        re.compile(r"kept: the one case of level (?P<level>[a-z]+)(?:\b.*)?"),
    ),
    ("kept: topic", re.compile(r"kept: topic (?P<topic>\d+), \S.*")),
    ("kept: no break run", re.compile(r"kept: no break run, \S.*")),
)
REMOVED_FORMS = (
    ("removed: by main", re.compile(r"removed: by main in [0-9a-f]{7,40}, \S.*")),
    ("removed: no topic", re.compile(r"removed: \S.*, no topic")),
    (
        "removed: red on the clean branch",
        re.compile(r"removed: red on the clean branch, \S.*"),
    ),
)
SAME_BREAK = "removed: the same break as "
# One `TEST (` of a `the same break as` line: an id with no space and no parenthesis.
CATCHER = re.compile(r"(?P<test>[^\s()]+) \(")
# What stands between two `TEST (BREAK)` of one line.
NEXT = "; "


@dataclass(frozen=True, slots=True)
class Line:
    """One line of a record file: where it is, the test's id and its verdict."""

    where: str
    test: str
    verdict: str


@dataclass(frozen=True, slots=True)
class Known:
    """What a verdict is checked against: the number of topics, the tests the record keeps, the
    tests of `before.tsv`, and the tests of the branch's `tests/`."""

    topics: int
    kept: frozenset[str]
    before: frozenset[str]
    branch: frozenset[str]


def inventory_module() -> ModuleType:
    """The lens task's `inventory.py`, loaded by its path: `-I` keeps its folder off the path."""
    path = LENS / "inventory.py"
    spec = importlib.util.spec_from_file_location("inventory", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"{path} cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def listed(path: Path) -> list[str]:
    """The ids of a list beside this file, one on each line that is not empty."""
    texts = path.read_text(encoding="utf-8").splitlines()
    return [text.strip() for text in texts if text.strip()]


def record_lines(folder: Path) -> tuple[list[Line], list[str]]:
    """The lines of each `*.tsv` of the record's folder, and each line of no id and verdict."""
    lines: list[Line] = []
    problems: list[str] = []
    for file in sorted(folder.glob("*.tsv")):
        texts = file.read_text(encoding="utf-8").splitlines()
        for number, text in enumerate(texts, start=1):
            where = f"{file.relative_to(ROOT).as_posix()}:{number}"
            if not text.strip():
                continue
            parts = text.split("\t")
            if len(parts) != FIELDS or not all(part.strip() for part in parts):
                problems.append(
                    f"{where}: not a test id, a tab and a verdict: {text!r}"
                )
                continue
            lines.append(Line(where, parts[0].strip(), parts[1].strip()))
    return lines, problems


def closing(text: str, start: int) -> int | None:
    """The place of the `)` that closes the `(` just before `start`, or None when none does."""
    depth = 1
    for place in range(start, len(text)):
        if text[place] == "(":
            depth += 1
        elif text[place] == ")":
            depth -= 1
            if not depth:
                return place
    return None


def catchers(rest: str) -> list[str] | None:
    """The TEST of each `TEST (BREAK)` of `rest`, joined by `; `, or None when `rest` has
    another form or a BREAK with no words."""
    tests: list[str] = []
    while True:
        found = CATCHER.match(rest)
        if found is None:
            return None
        end = closing(rest, found.end())
        if end is None or not rest[found.end() : end].strip():
            return None
        tests.append(found["test"])
        rest = rest[end + 1 :]
        if not rest:
            return tests
        if not rest.startswith(NEXT):
            return None
        rest = rest.removeprefix(NEXT)


def same_break_problem(verdict: str, known: Known) -> str | None:
    """Why a `the same break as` verdict does not hold, or None when it holds."""
    tests = catchers(verdict.removeprefix(SAME_BREAK))
    if tests is None:
        return (
            f"not the form `{SAME_BREAK}TEST (BREAK)`, with `; TEST (BREAK)` for each "
            f"further break: {verdict!r}"
        )
    wrong = [
        test
        for test in tests
        if test not in known.kept
        and not (test in known.before and test in known.branch)
    ]
    if not wrong:
        return None
    return "; ".join(
        f"{test} is neither a test the record keeps nor a test of before.tsv on the branch"
        for test in wrong
    )


def form_of(verdict: str) -> tuple[str, dict[str, str | None]] | None:
    """The name of the kept or removed form a verdict has, with what it names, or None."""
    for name, form in (*KEPT_FORMS, *REMOVED_FORMS):
        found = form.fullmatch(verdict)
        if found is not None:
            return name, found.groupdict()
    return None


def form_problem(verdict: str, known: Known) -> str | None:
    """Why a verdict has no form of the chart, or None when it has one."""
    if verdict.startswith(SAME_BREAK):
        return same_break_problem(verdict, known)
    found = form_of(verdict)
    if found is None:
        return f"no form of the chart: {verdict!r}"
    return named_problem(found[1], known.topics)


def named_problem(named: dict[str, str | None], topics: int) -> str | None:
    """Why the level or the topic a kept verdict names does not exist, or None."""
    level = named.get("level")
    if level is not None and level not in LEVELS:
        return f"no level {level} in tests/levels.py"
    topic = named.get("topic")
    if topic is not None and not 1 <= int(topic) <= topics:
        return f"no topic {topic} among the {topics} of flow.topics"
    return None


def counted_problems(inventory: list[str], lines: list[Line]) -> list[str]:
    """Each test of the inventory with no line in the record, or with more than one."""
    counts = Counter(line.test for line in lines)
    problems = [f"{test}: no line in record/" for test in inventory if not counts[test]]
    problems.extend(
        f"{test}: {counts[test]} lines in record/"
        for test in inventory
        if counts[test] > 1
    )
    return problems


def line_problems(line: Line, inventory: set[str], known: Known) -> list[str]:
    """Each problem of one record line: its id, its form, and its test on the branch."""
    problems: list[str] = []
    if line.test not in inventory:
        problems.append(
            f"{line.where}: {line.test} is no line of inventory.tsv or after.tsv"
        )
    why = form_problem(line.verdict, known)
    if why is not None:
        problems.append(f"{line.where}: {why}")
    if line.verdict.startswith("kept:") and line.test not in known.branch:
        problems.append(
            f"{line.where}: kept, and the branch's tests/ has no {line.test}"
        )
    if line.verdict.startswith("removed:") and line.test in known.branch:
        problems.append(
            f"{line.where}: removed, and the branch's tests/ still has {line.test}"
        )
    return problems


def problems_of(inventory: list[str], lines: list[Line], known: Known) -> list[str]:
    """Each problem of the record against the inventory, before.tsv and the branch's tests."""
    problems = counted_problems(inventory, lines)
    for line in lines:
        problems.extend(line_problems(line, set(inventory), known))
    return problems


def tally(lines: list[Line]) -> Counter[str]:
    """The number of lines of each form of the chart."""
    names: Counter[str] = Counter()
    for line in lines:
        if line.verdict.startswith(SAME_BREAK):
            names["removed: the same break"] += 1
            continue
        found = form_of(line.verdict)
        names[found[0] if found is not None else "no form"] += 1
    return names


def main() -> int:
    """Print each problem of the record and exit 1, or its counts and exit 0."""
    inventory = listed(INVENTORY) + listed(AFTER)
    lines, problems = record_lines(RECORD) if RECORD.is_dir() else ([], [])
    topics = len(tomllib.loads(SETTINGS.read_text(encoding="utf-8"))["flow"]["topics"])
    known = Known(
        topics=topics,
        kept=frozenset(line.test for line in lines if line.verdict.startswith("kept:")),
        before=frozenset(listed(BEFORE)),
        branch=frozenset(inventory_module().test_ids(ROOT / "tests")),
    )
    problems.extend(problems_of(inventory, lines, known))
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} problems in the record", file=sys.stderr)
        return 1
    kept = sum(line.verdict.startswith("kept:") for line in lines)
    print(
        f"the record holds {len(lines)} tests: {kept} kept, {len(lines) - kept} removed"
    )
    for name, count in sorted(tally(lines).items()):
        print(f"{name}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
