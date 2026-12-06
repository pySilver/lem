"""The one line of the personas' read on the criteria page, in plain words, right under the
question (criterion 1 of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): how
many test readers (personas) answered, how many criteria they flagged, and where the two AI
models (the model families) answered differently; or the skip's line.

A read that ended before a change from his note is of the text before it: the line says so,
since nobody reads the new text again, and the pull request says that the criteria changed after
their read. Which answers flagged which criterion is the session's cards (`criteria_cards.py`)
and the fold of the readers' own words.
"""

from typing import TYPE_CHECKING

from lem.model.asks.criteria_said import newest
from lem.model.criteria import skip

if TYPE_CHECKING:
    from lem.records.approvals import PersonaRead
    from lem.records.task import Task

BEFORE = (
    "Nobody reads this text again, and the pull request says that the criteria changed "
    "after their read."
)
CHANGED = "before the owner's note changed them"
DIFFER = "; the two AI models differ"


def readers_of(count: int) -> str:
    """`count` test readers, in the plain words of the page: "3 test readers (personas)"."""
    if count == 1:
        return "1 test reader (persona)"
    return f"{count} test readers (personas)"


def flags_of(read: PersonaRead) -> str:
    """The criteria a read flagged, in plain words: "1 criterion is flagged"."""
    if not read.flagged:
        return "no criterion is flagged"
    if read.flagged == 1:
        return "1 criterion is flagged"
    return f"{read.flagged} criteria are flagged"


def numbers_of(numbers: tuple[int, ...]) -> str:
    """Criteria by their numbers: "criterion 3", "criteria 2 and 3", "criteria 1, 2 and 4"."""
    said = [str(number) for number in sorted(numbers)]
    if len(said) == 1:
        return f"criterion {said[0]}"
    *first, last = said
    listed = ", ".join(first)
    return f"criteria {listed} and {last}"


def split_of(read: PersonaRead) -> str:
    """The two AI models that read the criteria and answered differently, and on which
    criteria when the read names them; nothing when they agree."""
    if read.split_on:
        named = numbers_of(read.split_on)
        return f"{DIFFER} on {named}"
    return DIFFER if read.split else ""


def who_of(read: PersonaRead) -> str:
    """Who read: the test readers that answered, of those asked when some gave no answer."""
    if read.answered == read.asked:
        return readers_of(read.answered)
    return f"{read.answered} of {readers_of(read.asked)}"


def found_of(read: PersonaRead, *, before: bool) -> str:
    """What a read found, as one sentence of plain words: who read, the criteria flagged, and
    the models that differ; `before` when the read was of the text before his change."""
    if not read.answered:
        asked = readers_of(read.asked)
        return f"None of the {asked} asked gave an answer."
    these = f"these criteria {CHANGED}" if before else "these criteria"
    who = who_of(read)
    flags = flags_of(read) + split_of(read)
    return f"{who} read {these}, and {flags}."


def read_line(task: Task) -> str | None:
    """The one line of the read, in plain words: the skip's line, the newest read's result, or
    that the read was of the text before a change; None with no read and no skip."""
    said = skip.told(task.criteria)
    read = newest(task)
    if said is not None or read is None:
        return said
    before = len(task.criteria.changed) > read.changes
    found = found_of(read, before=before)
    return f"{found} {BEFORE}" if before else found
