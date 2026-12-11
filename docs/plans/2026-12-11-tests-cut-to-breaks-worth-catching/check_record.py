"""The check of the cut's record: one line in `record/*.tsv` for each line of `inventory.tsv`.

A line of a record file is a test's id as `inventory.py list` writes it, a tab, and its verdict,
in one of the forms of the plan's chart. A `kept:` verdict may carry more words after its form
(the subclasses that run a base suite, the screens a browser case goes through):

- `kept: guard of history.md`
- `kept: two-release rule`
- `kept: main screen NAME`
- `kept: the one case of level NAME`, NAME a level of `tests/levels.py`
- `kept: topic N, WHAT`, N a topic of `flow.topics` in `.lem/settings.toml`
- `removed: WHAT, no topic`
- `removed: the same break as TEST`, TEST the id of a test the record keeps

A kept verdict of a test that the base renamed after the inventory ends with
` (renamed on the base to NEW_ID)`: the line's first field stays the inventory's id, and the
branch must hold NEW_ID in its place.

It names each problem on a line of its own and exits 1: a test of `inventory.tsv` with no line
or with two; a line that is no id and verdict, or whose id `inventory.tsv` does not hold; a
verdict of no form above; a kept test that the branch's `tests/` does not hold (by its new id when
the base renamed it), or a removed one that it still holds, by the AST walk of `inventory.py`.
With no problem it prints the counts and exits 0. Run from the checkout's root:
`.venv/bin/python -I -B PATH/check_record.py`.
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
INVENTORY = HERE / "inventory.tsv"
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
KEPT_FORMS = (
    re.compile(r"kept: guard of history\.md(?:\b.*)?"),
    re.compile(r"kept: two-release rule(?:\b.*)?"),
    re.compile(r"kept: main screen \S.*"),
    re.compile(r"kept: the one case of level (?P<level>[a-z]+)(?:\b.*)?"),
    re.compile(r"kept: topic (?P<topic>\d+), \S.*"),
)
NO_TOPIC = re.compile(r"removed: \S.*, no topic")
SAME_BREAK = re.compile(r"removed: the same break as (?P<test>\S+)")
RENAMED = re.compile(r" \(renamed on the base to (?P<test>\S+)\)$")


@dataclass(frozen=True, slots=True)
class Line:
    """One line of a record file: where it is, the test's id and its verdict."""

    where: str
    test: str
    verdict: str


def inventory_module() -> ModuleType:
    """`inventory.py` beside this file, loaded by its path: `-I` keeps its folder off the path."""
    spec = importlib.util.spec_from_file_location("inventory", HERE / "inventory.py")
    if spec is None or spec.loader is None:
        raise SystemExit(f"{HERE / 'inventory.py'} cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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


def form_problem(verdict: str, topics: int, kept: set[str]) -> str | None:
    """Why a verdict has no form of the chart, or None when it has one."""
    for form in KEPT_FORMS:
        found = form.fullmatch(verdict)
        if found is not None:
            return named_problem(found.groupdict(), topics)
    same = SAME_BREAK.fullmatch(verdict)
    if same is not None:
        test = same["test"]
        return None if test in kept else f"{test} is no test the record keeps"
    if NO_TOPIC.fullmatch(verdict) is not None:
        return None
    return f"no form of the chart: {verdict!r}"


def named_problem(named: dict[str, str | None], topics: int) -> str | None:
    """Why the level or the topic a kept verdict names does not exist, or None."""
    level = named.get("level")
    if level is not None and level not in LEVELS:
        return f"no level {level} in tests/levels.py"
    topic = named.get("topic")
    if topic is not None and not 1 <= int(topic) <= topics:
        return f"no topic {topic} among the {topics} of flow.topics"
    return None


def on_branch(line: Line) -> str:
    """The id the branch holds for the line's test: the base's new id when it renamed it."""
    renamed = RENAMED.search(line.verdict)
    return line.test if renamed is None else renamed["test"]


def problems_of(inventory: list[str], lines: list[Line], branch: set[str]) -> list[str]:
    """Each problem of the record against the inventory and the branch's tests."""
    topics = len(tomllib.loads(SETTINGS.read_text(encoding="utf-8"))["flow"]["topics"])
    counts = Counter(line.test for line in lines)
    kept = {line.test for line in lines if line.verdict.startswith("kept:")}
    listed = set(inventory)
    problems = [f"{test}: no line in record/" for test in inventory if not counts[test]]
    problems.extend(
        f"{test}: {counts[test]} lines in record/"
        for test in inventory
        if counts[test] > 1
    )
    for line in lines:
        if line.test not in listed:
            problems.append(f"{line.where}: {line.test} is no line of inventory.tsv")
        why = form_problem(line.verdict, topics, kept)
        if why is not None:
            problems.append(f"{line.where}: {why}")
        if line.verdict.startswith("kept:") and on_branch(line) not in branch:
            problems.append(
                f"{line.where}: kept, and the branch's tests/ has no {on_branch(line)}"
            )
        if line.verdict.startswith("removed:") and line.test in branch:
            problems.append(
                f"{line.where}: removed, and the branch's tests/ still has {line.test}"
            )
    return problems


def main() -> int:
    """Print each problem of the record and exit 1, or its counts and exit 0."""
    texts = INVENTORY.read_text(encoding="utf-8").splitlines()
    inventory = [text.strip() for text in texts if text.strip()]
    lines, problems = record_lines(RECORD) if RECORD.is_dir() else ([], [])
    branch = set(inventory_module().test_ids(ROOT / "tests"))
    problems.extend(problems_of(inventory, lines, branch))
    for problem in problems:
        print(problem)
    if problems:
        print(f"{len(problems)} problems in the record", file=sys.stderr)
        return 1
    kept = sum(line.verdict.startswith("kept:") for line in lines)
    print(
        f"the record holds {len(lines)} tests: {kept} kept, {len(lines) - kept} removed"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
