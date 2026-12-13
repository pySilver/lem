"""The checks in the pull request body (criteria 5 and 9 of
`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`, task 5): the results line
(`pr_results.block`, through `checks_line` and both its paths, the one command and the many) and
the line of a red run since the owner's approval (`runs_said.red_words`) say the result and the
tip outside any fold; a red run names its failed command and its exit, a refused run its reason;
and a command's last line is only inside a closed fold, in a fenced code block whose fence is
the larger of three backticks and one more than the longest run of backticks in the line, so
that it opens whole, byte for byte.

The entries are made from their JSON form, as the store reads them, so that a key the release
before does not know (`run` and `refused` of `CheckEnd`, `exit` of `CommandEnd`) is read past
there as it is in a record, and the case fails on what the body says."""

import re
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING, Literal

import msgspec
import pytest
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.app.landing import pr_results
from lem.model.landing import runs_said
from lem.model.landing.propose import Proposal
from lem.records.journal.landing import CheckEnd
from lem.records.landing.checks import Checked, Outcome
from lem.records.landing.propose import Proposed
from lem.records.landing.record import Landing
from unit.landing import worlds

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.record import Record

TIP = "d432457145c1bfc2cd53b9433afc530bd73fe5c7"
COMMAND = ".venv/bin/python -I -B tests --level landing"
LINT = "node_modules/.bin/eslint skills tools"
LINT_LAST = "0 problems"
OUTPUT = "checks/landing-1.txt"
# What the checks refused, in the owner's words (`Verdict.refused`).
REASON = "the tests of criterion 2 pass on the base commit too"
# The head of the test entry's last line, then the word-limit findings that make it long, with
# a text that Markdown would read as bold, as the end of a fold and as a fence.
HEAD = "total: collected 1942, passed 1942, skipped 0, failed 0, status **ok**; over the limit: "
TRAP = 'docs/board.md: 26 words, "</details> then ``` and more ..."'
FINDING = 'docs/pull-request.md: 26 words, "When the checks find it ..."; '
# The length of the last line of `repair-page-keeps-what-did-not-change`.
LENGTH = 3729
LAST = (HEAD + TRAP + "; " + FINDING * 80)[:LENGTH]
# A line that opens a fenced code block, maybe indented in a list, and an info string after it.
OPENS = re.compile(r"^(?P<indent> *)(?P<fence>`{3,})[^`]*$")
# The exit of a command, as `exit 1`, `exit code 1` or `exits 1`.
EXIT_1 = re.compile(r"exit\D{0,6}\b1\b")

type Ending = Literal["passed", "red", "refused"]


@dataclass(frozen=True, kw_only=True)
class Fenced:
    """One fenced code block of a text: how many folds it sits in, its fence and its text."""

    depth: int
    fence: str
    text: str


@dataclass(frozen=True, kw_only=True)
class Read:
    """A Markdown text as the forge draws it: the lines outside every fold, each fenced code
    block, and how many folds stay open at its end."""

    outside: str
    fenced: tuple[Fenced, ...]
    open: int


def closes(line: str, fence: str) -> bool:
    """Whether `line` closes the fenced code block opened with `fence`."""
    bare = line.strip()
    return len(bare) >= len(fence) and set(bare) == {"`"}


def read(text: str) -> Read:
    """`text` read line by line: a `<details>` line opens a fold, a line with `</details>`
    outside a fenced block closes one, and a fenced block ends at a fence as long as its own."""
    lines = text.split("\n")
    outside: list[str] = []
    fenced: list[Fenced] = []
    depth = 0
    index = 0
    while index < len(lines):
        line = lines[index]
        opened = OPENS.match(line)
        if opened:
            indent, fence = opened.group("indent"), opened.group("fence")
            end = index + 1
            while end < len(lines) and not closes(lines[end], fence):
                end += 1
            inner = (one.removeprefix(indent) for one in lines[index + 1 : end])
            fenced.append(Fenced(depth=depth, fence=fence, text="\n".join(inner)))
            if not depth:
                outside.extend(lines[index : end + 1])
            index = end + 1
            continue
        if line.lstrip().startswith("<details>"):
            depth += 1
        elif "</details>" in line and depth:
            depth -= 1
        elif not depth:
            outside.append(line)
        index += 1
    return Read(outside="\n".join(outside), fenced=tuple(fenced), open=depth)


def at(minutes: int) -> str:
    """The moment `minutes` after the record's moment, as the journal writes it."""
    return msgspec.json.encode(MOMENT + timedelta(minutes=minutes)).decode().strip('"')


def outcome(command: str, *, code: int, last: str) -> Outcome:
    """One command's outcome in `landing.checked`: it passed when it exits 0."""
    return Outcome(
        command=command, exit=code, last=last, output=OUTPUT, passed=not code
    )


def command(found: Outcome, *, old: bool = False) -> dict[str, object]:
    """The command of `found` in a `CheckEnd`'s JSON form, with its exit, or with none for an
    end of the release before (`old`)."""
    shown: dict[str, object] = {
        "name": found.command,
        "passed": found.passed,
        "last": found.last,
        "output": found.output,
    }
    return shown if old else {**shown, "exit": found.exit}


def ended(
    kind: Ending, outcomes: tuple[Outcome, ...], *, old: bool = False
) -> CheckEnd:
    """The run's end on `TIP` from its JSON form, with its run id and, refused, its reason; an
    end of the release before (`old`) has neither, and its commands no exit."""
    said = {
        "passed": "export-notes: the checks passed; nothing for you",
        "red": "export-notes: the checks are red; a builder repairs it",
        "refused": f"export-notes: the checks refused the change: {REASON}",
    }[kind]
    entry: dict[str, object] = {
        "kind": "check-end",
        "at": at(5),
        "outcome": kind,
        "say": said,
        "commands": [command(one, old=old) for one in outcomes],
        "seconds": 233,
        "tip": TIP,
    }
    if not old:
        entry["run"] = "run-7"
    if kind == "refused" and not old:
        entry["refused"] = REASON
    return msgspec.convert(entry, type=CheckEnd)


def landed(kind: Ending, outcomes: tuple[Outcome, ...]) -> Record:
    """A task whose newest run of the checks is `kind` on `TIP`, with `outcomes`."""
    run = Checked(
        tip=TIP,
        tree=worlds.TREE,
        base=worlds.BASE,
        inputs="inputs",
        outcome=kind,
        outcomes=outcomes,
        run="run-7",
        at=MOMENT + timedelta(minutes=4),
    )
    made = worlds.task()
    landing = replace(made.landing or Landing(), checked=run)
    return replace(
        made, landing=landing, journal=(*made.journal, ended(kind, outcomes))
    )


PROPOSAL = Proposal(
    push=False,
    proposed=Proposed(
        tip=TIP, base=worlds.BASE, green=False, who_acts="owner", at=MOMENT
    ),
)


def results(kind: Ending, *outcomes: Outcome) -> Callable[[], str]:
    """The results block of the body for a newest run `kind` with `outcomes`."""

    def said() -> str:
        return "\n".join(pr_results.block(landed(kind, outcomes), PROPOSAL).lines)

    return said


def red_line(kind: Ending, *outcomes: Outcome, old: bool = False) -> Callable[[], str]:
    """The line of a red run since the owner's approval, for a run `kind` with `outcomes`."""

    def said() -> str:
        return runs_said.red_words(ended(kind, outcomes, old=old))

    return said


@dataclass(frozen=True, kw_only=True)
class Row:
    """A text of the body, and the values it must carry outside every fold."""

    text: Callable[[], str]
    carries: tuple[str, ...] = ()
    exit_1: bool = False


GREEN = outcome(COMMAND, code=0, last=LAST)
RED = outcome(COMMAND, code=1, last=LAST)
LINTED = outcome(LINT, code=0, last=LINT_LAST)
SHORT = TIP[:7]
ROWS = {
    "results, one command, passed": Row(
        text=results("passed", GREEN), carries=(SHORT,)
    ),
    "results, one command passed, the run refused": Row(
        text=results("refused", GREEN), carries=(SHORT, REASON)
    ),
    "results, every command passed, the run refused": Row(
        text=results("refused", LINTED, GREEN), carries=(SHORT, REASON)
    ),
    "results, one command exits 1": Row(
        text=results("red", RED), carries=(SHORT, COMMAND), exit_1=True
    ),
    "results, the last of two commands exits 1": Row(
        text=results("red", LINTED, RED), carries=(SHORT, COMMAND), exit_1=True
    ),
    "red run since the approval, its command exits 1": Row(
        text=red_line("red", RED), carries=(SHORT, COMMAND), exit_1=True
    ),
    "red run since the approval, refused with every command passed": Row(
        text=red_line("refused", GREEN), carries=(SHORT, REASON)
    ),
    "red run since the approval, an end of the release before": Row(
        text=red_line("red", RED, old=True), carries=(SHORT, COMMAND)
    ),
}


@pytest.mark.parametrize("name", ROWS)
def test_criterion_5_the_body_gives_the_result_outside_the_fold_and_the_last_line_inside(
    name: str,
) -> None:
    row = ROWS[name]
    shown = read(row.text())
    assert not shown.open, f"{name}: a fold is not closed"
    assert LAST[:40] not in shown.outside, f"{name}: the last line is outside a fold"
    for value in row.carries:
        assert value in shown.outside, f"{name}: {value!r} is not outside the fold"
    if row.exit_1:
        assert EXIT_1.search(shown.outside), (
            f"{name}: the exit 1 is not outside the fold"
        )


def test_criterion_9_the_fold_of_the_body_opens_on_the_last_line_byte_for_byte() -> (
    None
):
    text = results("passed", GREEN)()
    shown = read(text)
    longest = max(len(run) for run in re.findall(r"`+", LAST))
    held = [one for one in shown.fenced if one.text == LAST]
    assert held, "no fenced code block holds the last line whole"
    assert all(one.depth for one in held), "the last line is outside a fold"
    assert all(len(one.fence) >= max(3, longest + 1) for one in held), (
        "the fence is short"
    )
    assert not shown.open, "a fold is not closed"
    assert LAST not in shown.outside
