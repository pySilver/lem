"""The two parts of the session's cards file that are no card (criteria 9 and 10 of
`docs/plans/2026-12-09-lem-proposes-the-split.md`): the code check's one line, a line that opens
with `Code check:` (`code_check.py`), and the section "Left out / taken as given", from its
heading `## Left out / taken as given` to the next heading or the file's end, one item to a line
with its reason in a few words. Each is taken out of the file wherever it stands, outside a code
block, before the cards are read; a file with two code check lines or two such sections is
refused. The section is the session's text: Lem shows it as written and checks nothing of it,
since which decisions count as taken without a question is the session's judgment.
"""

import re

from lem.kernel.errors import Refusal
from lem.model.criteria import fences
from lem.model.criteria.layout import code_of
from lem.records.base import Frozen

LEFT_OUT = "Left out / taken as given"
LEFT_HEADING = re.compile(r"^##\s+Left out\s*/\s*taken as given\s*$", re.IGNORECASE)
ANY_HEADING = re.compile(r"^#{1,3}\s")
VERDICT = re.compile(r"^Code check:", re.IGNORECASE)
# The code of the refusals of the cards file (`criteria_cards.py`).
CODE = "criteria-cards"
ONCE = (
    "keep one Code check: line and one ## Left out / taken as given section in the cards "
    "file, then run lem ask put SLUG --criteria --cards FILE again"
)


class Sections(Frozen, frozen=True, kw_only=True):
    """The cards file taken apart: the code check's line, the items of "Left out / taken as
    given" under its heading, each None when the file has none, and the rest of the file."""

    verdict: str | None = None
    left_out: str | None = None
    rest: str = ""


def once(found: list[int], what: str, path: str) -> int | None:
    """The one line of `found`, or None with none; refused when there are two."""
    if len(found) > 1:
        raise Refusal(CODE, f"{path} holds {what} {len(found)} times", ONCE)
    return found[0] if found else None


def left_span(rows: list[str], code: frozenset[int], path: str) -> range:
    """The lines of the section "Left out / taken as given", its heading too; none when the
    file has no such section."""
    heads = [
        index
        for index, row in enumerate(rows)
        if index not in code and LEFT_HEADING.match(row.strip())
    ]
    first = once(heads, f"the heading ## {LEFT_OUT}", path)
    if first is None:
        return range(0)
    after = (
        index
        for index in range(first + 1, len(rows))
        if index not in code and ANY_HEADING.match(rows[index])
    )
    return range(first, next(after, len(rows)))


def verdict_at(rows: list[str], skipped: frozenset[int], path: str) -> int | None:
    """The code check's line among the lines `skipped` does not hold, or None."""
    said = [
        index
        for index, row in enumerate(rows)
        if index not in skipped and VERDICT.match(row.strip())
    ]
    return once(said, "a Code check: line", path)


def rest_of(rows: list[str], span: range, line: int | None) -> str:
    """The file's text but the section `span` and the code check's line `line`."""
    gone = {*span, line}
    kept = (row for index, row in enumerate(rows) if index not in gone)
    return "\n".join(kept)


def sections_of(text: str, path: str) -> Sections:
    """The cards file `path`, whose text is `text`, taken apart."""
    rows = text.split("\n")
    code = code_of(fences.fences(rows))
    span = left_span(rows, code, path)
    line = verdict_at(rows, code | frozenset(span), path)
    listed = "\n".join(rows[index] for index in span[1:])
    return Sections(
        verdict=None if line is None else rows[line].strip(),
        left_out=listed.strip("\n") or None,
        rest=rest_of(rows, span, line),
    )
