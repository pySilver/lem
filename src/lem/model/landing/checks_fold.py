"""A command of the checks in the text of the pull request: what it gave, in words, and its last
line whole in a closed fold (`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`, criteria
5 and 9, task 5).

A command passed, failed with its exit, or failed with no exit where an end of the release before
kept none. Its last line goes into a fold of the shape of `app/landing/pr_folds.py` (`fold`): its
summary line, a blank line, the line in a fenced code block, a blank line and `</details>`, so
that nothing of a long line is outside the fold and nothing of it is cut. The fence is the larger
of three backticks, the least that CommonMark opens a fenced block with, and one more than the
longest run of backticks in the line, which no run inside it can close (decision 6). So a
`</details>`, a `**` or a fence in the line stays literal text, and the fold opens on the line
byte for byte.

Each line of a fold but a blank one starts with two spaces. Under the list item of a command the
fold sits in that item; outside a list CommonMark reads it the same, as it takes off up to three
spaces before a fold's tag and a fence, and before each line of a fenced block as many as before
its fence. So no line of a command's output starts a row of the text, and none is read as a row
of Lem's own, such as the opening of the fold of the decisions that `app/landing/merge_fold.py`
(`placed`) looks for.

The rule sits in `model` because the line of a red run since the owner's approval
(`runs_said.py`) writes it as well as the results and the details (`app/landing/pr_results.py`,
`pr_checks.py`)."""

import html
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.model.landing.checks_result import Ran

# A fence opens a fenced block with three backticks or more (CommonMark).
LEAST = 3
BACKTICK = "`"
RUNS = re.compile(r"`+")
OPENING = "<details><summary>{0}</summary>"
CLOSE = "</details>"
SUMMARY = "The last line of {0}"
# Before each line of a fold but a blank one.
INDENT = "  "


def said(ran: Ran) -> str:
    """What the command of `ran` gave: passed, failed with its exit, or failed alone where the
    end kept no exit."""
    if ran.passed:
        return "passed"
    if ran.exit is None:
        return "failed"
    return f"failed with exit {ran.exit}"


def failures(failed: tuple[Ran, ...]) -> str:
    """Each command of `failed` by its name and what it gave, in the order they ran."""
    listed = (f"`{ran.command}` {said(ran)}" for ran in failed)
    return "; ".join(listed)


def sentence(head: str, parts: tuple[str | None, ...]) -> str:
    """`head`, then each of `parts` that holds words, after a colon and split by semicolons."""
    words = "; ".join(filter(None, parts))
    return f"{head}: {words}" if words else head


def fence_of(text: str) -> str:
    """The fence of a fenced block that holds `text` whole: the larger of three backticks and
    one more than the longest run of backticks in it."""
    runs = RUNS.findall(text)
    longest = max(map(len, runs), default=0)
    return BACKTICK * max(LEAST, longest + 1)


def fenced(text: str) -> tuple[str, str, str]:
    """`text` whole in a fenced block: its fence, the text and the fence again."""
    fence = fence_of(text)
    return (fence, text, fence)


def folded(summary: str, text: str) -> tuple[str, ...]:
    """A closed fold named `summary` around `text` in a fenced block, a blank line on each side
    of the block, as `pr_folds.fold` lays a fold out."""
    opening = OPENING.format(html.escape(summary, quote=False))
    return (opening, "", *fenced(text), "", CLOSE)


def indented(line: str) -> str:
    """A line of a fold after `INDENT`, or a blank line as it is."""
    return f"{INDENT}{line}" if line else ""


def folds(shown: tuple[Ran, ...]) -> tuple[str, ...]:
    """The fold of the last line of each command of `shown` that printed one, each after a blank
    line, and each of its lines but a blank one after `INDENT`."""
    lines: list[str] = []
    for ran in shown:
        if ran.last:
            fold = folded(SUMMARY.format(ran.command), ran.last)
            lines.extend(("", *map(indented, fold)))
    return tuple(lines)
