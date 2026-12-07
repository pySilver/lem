"""A persona's rewrite of a criterion's sentence in the text of the criteria (`lem criteria
rewrite`; criterion 5 of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): the
new text, with that sentence on one line in its place, every other line kept, and its case kept.

The new text is read again, and a text in which anything but that sentence changed is refused:
a sentence that runs past a blank line, or a `--now` that reads as more than one sentence of a
criterion.
"""

import re
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.asks import marks_lines
from lem.model.criteria import digest
from lem.model.criteria.layout import layout_of
from lem.model.criteria.read import Sheet, sheet_of
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.criterion import Criterion

NAME = "criteria.md"
PREFIX = re.compile(r"^\d+\.\s+")


class Asked(Frozen, frozen=True, kw_only=True):
    """A rewrite as the command asks it: the criterion's number, its sentence before and after,
    and the persona who gave it."""

    number: int
    was: str
    now: str
    by: str


def sentence_of(criteria: tuple[Criterion, ...], number: int) -> str:
    """The sentence of criterion `number`; refused when there is none."""
    found = [one.text for one in criteria if one.number == number]
    if not found:
        raise Refusal(
            "no-criterion",
            f"the criteria have no criterion {number}",
            "--number names a criterion of criteria.md, by its number",
        )
    return found[0]


def replaced(text: str, number: int, now: str) -> str:
    """`text` with the sentence of criterion `number` replaced by `now`, on one line, after
    its number as the line wrote it."""
    rows = text.split("\n")
    layout = layout_of(text, NAME)
    start = marks_lines.opened(rows, layout).get(number)
    if start is None:
        raise unfit(number)
    after = rows[marks_lines.sentence_end(rows, layout, start) + 1 :]
    line = opening(rows[start]) + now
    return "\n".join((*rows[:start], line, *after))


def opening(row: str) -> str:
    """The number of a criterion's line as the line writes it: `3. `."""
    found = PREFIX.match(row)
    return found.group(0) if found else ""


def expected(sheet: Sheet, number: int, now: str) -> Sheet:
    """The criteria of `sheet` with the sentence `now` for criterion `number`, all else kept."""
    criteria = tuple(
        replace(one, text=now) if one.number == number else one
        for one in sheet.criteria
    )
    return replace(
        sheet, criteria=criteria, digest=digest.of_tests(sheet.size, criteria)
    )


def rewritten(text: str, asked: Asked) -> str:
    """The criteria `text` with the sentence of criterion `asked.number` rewritten; refused
    when anything else of the criteria would change with it."""
    sheet = sheet_of(text, NAME)
    sentence_of(sheet.criteria, asked.number)
    now = " ".join(asked.now.split())
    new = replaced(text, asked.number, now)
    if sheet_of(new, NAME) != expected(sheet, asked.number, now):
        raise unfit(asked.number)
    return new


def unfit(number: int) -> Refusal:
    """The refusal of a rewrite that would change more of the criteria than its sentence."""
    return Refusal(
        "rewrite-form",
        f"criterion {number} of {NAME} does not take --now as its one sentence: "
        "something else of the criteria would change with it",
        "give --now as one sentence with no number and no list line, and keep the sentence "
        "of the criterion in criteria.md on the lines of its number, with no blank line in it",
    )
