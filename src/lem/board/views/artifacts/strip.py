"""The parts of a merge review that the Artifacts page draws, read from its text alone
(`skills/lem/prompts/merge.md`, "Write"): the verdict's line, the `Base:` and `Gap:` lines under
it, the facts of its strip, and the commits that moved on the base.

The strip is each list item before the first heading, in its order (Lem's read O1a). An item that
opens with a commit's short hash is a line of what moved on the base (`- SHORT SUBJECT: WHY`), and
those go to a list of their own. An item's label is its words before its first `: ` only when
they are four words or fewer with no full stop (`Checks`, `Not yet seen`); any other item is a
fact with no label, its whole text (the plan talk's question 4). Of the 168 merge reviews of this
repository, 1 had the five facts by name, 23 a `- Checks:` line and 64 no list (the criteria's
obstacle 1, 2026-12-11): a review with no list keeps its verdict alone.

A text whose first line is no `Verdict:` line has no parts (None), and the page shows it whole.
"""

import re

from lem.board.inputs.task.artifacts import Fact
from lem.records.base import Frozen

VERDICT = "Verdict:"
UNDER = ("Base:", "Gap:")
# The words of a label at most, as the plan talk's question 4 settled them.
LABEL_WORDS = 4
SEPARATOR = ": "
BULLET = re.compile(r"^[-*+]\s+(?P<text>.*)$")
SHORT = re.compile(r"^`?[0-9a-f]{7,40}`?\s")
FENCE = ("```", "~~~")


class Parts(Frozen, frozen=True, kw_only=True):
    """A merge review in its parts: its verdict's word, its first line, the lines under it,
    the facts of its strip, and the commits that moved on the base."""

    word: str
    first: str
    lines: tuple[str, ...] = ()
    facts: tuple[Fact, ...] = ()
    moved: tuple[str, ...] = ()


def parts_of(text: str) -> Parts | None:
    """The review `text` in its parts, or None when its first line is no verdict."""
    rows = [line.rstrip() for line in text.splitlines()]
    while rows and not rows[0].strip():
        rows.pop(0)
    if not rows or not rows[0].startswith(VERDICT):
        return None
    first, *rest = rows
    under = list(lines_under(rest))
    bullets = bullets_of(rest[len(under) :])
    return Parts(
        word=word_of(first),
        first=first,
        lines=tuple(under),
        facts=tuple(fact_of(bullet) for bullet in bullets if not SHORT.match(bullet)),
        moved=tuple(bullet for bullet in bullets if SHORT.match(bullet)),
    )


def word_of(first: str) -> str:
    """The verdict's word of the line `first`: `merge` of `Verdict: merge. Why.`."""
    said = first.removeprefix(VERDICT).strip()
    word, _, _ = said.partition(".")
    return word.strip().lower()


def lines_under(rows: list[str]) -> list[str]:
    """The `Base:` and `Gap:` lines right under the verdict's line, empty lines between
    them left out."""
    found: list[str] = []
    for row in rows:
        if row.startswith(UNDER):
            found.append(row)
        elif row.strip():
            break
    return found


def before_heading(rows: list[str]) -> list[str]:
    """The lines before the first heading, a `#` line inside a fenced block left in."""
    found: list[str] = []
    fenced = False
    for row in rows:
        if row.lstrip().startswith(FENCE):
            fenced = not fenced
        elif not fenced and row.startswith("#"):
            break
        found.append(row)
    return found


def bullets_of(rows: list[str]) -> list[str]:
    """The list items before the first heading, each with its wrapped lines joined into
    one."""
    bullets: list[str] = []
    inside = False
    for row in before_heading(rows):
        found = BULLET.match(row)
        wrapped = inside and wraps(row)
        if found is not None:
            bullets.append(found["text"])
        elif wrapped:
            bullets.append(" ".join((bullets.pop(), row.strip())))
        inside = found is not None or wrapped
    return [bullet.strip() for bullet in bullets]


def wraps(row: str) -> bool:
    """Whether the line `row` is indented text, which wraps the list item above it."""
    return row.startswith((" ", "\t")) and bool(row.strip())


def fact_of(bullet: str) -> Fact:
    """A fact of the strip: a label of four words or fewer with no full stop, else the whole
    item."""
    label, colon, said = bullet.partition(SEPARATOR)
    words = label.split()
    if colon and said.strip() and len(words) <= LABEL_WORDS and "." not in label:
        return Fact(label=label.strip(), text=said.strip())
    return Fact(text=bullet)
