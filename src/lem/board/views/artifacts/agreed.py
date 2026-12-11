"""The criteria on the Artifacts page, as the task's contract holds them: the newest approval of
the record with each change recorded after it applied (`model/decisions/changes.py`,
`changes_of`, its `expected`), each criterion with the steps of its case and with no test marks
(Lem's reads O2a, O6a, O7a and O8a). A criterion that a change after the approval added or
changed carries one mark that says so.

With no approval on record the page says `No criteria yet`, and a `criteria.md` the folder holds
shows under it, marked as not approved (Lem's read O3a): it is written before the owner's yes, so
it may be a draft.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs.task.artifacts import Agreed, Expected
from lem.board.views.artifacts import addresses, documents, spots, whole
from lem.model.criteria import digest
from lem.model.decisions.changes import changes_of

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World
    from lem.records.decisions import CriterionChanged

NONE_YET = "No criteria yet"
DRAFT = "not approved"
MARKS = MappingProxyType(
    {
        "added": "added after the approval",
        "changed": "changed after the approval",
    }
)


def agreed_of(world: World, seen: Seen) -> Agreed:
    """The task's criteria as its contract holds them, or the line in their place and the
    draft under it."""
    found = changes_of(seen.record.task)
    if found.expected is None:
        return drafted(world, seen)
    numbered = enumerate(found.expected, 1)
    return Agreed(
        criteria=tuple(
            expected(number, text, found.changes) for number, text in numbered
        )
    )


def expected(number: int, text: str, changes: tuple[CriterionChanged, ...]) -> Expected:
    """A criterion of the contract: its sentence, the steps of its case, and the mark of a
    change after the approval that wrote its text."""
    first, *steps = text.split("\n")
    return Expected(
        number=number, text=first, case=tuple(steps), mark=mark_of(text, changes)
    )


def mark_of(text: str, changes: tuple[CriterionChanged, ...]) -> str | None:
    """What the newest change that wrote the text `text` did to it, or None when no change
    wrote it."""
    wrote = [
        one.how
        for one in changes
        if one.how in MARKS and digest.same(one.now or "", text)
    ]
    return MARKS[wrote[-1]] if wrote else None


def drafted(world: World, seen: Seen) -> Agreed:
    """`No criteria yet`, with the draft of `criteria.md` under it when the folder holds
    one."""
    name = spots.CRITERIA_DOC
    if name not in seen.files:
        return Agreed(missing=NONE_YET)
    text = seen.text(name)
    if text is None:
        return Agreed(
            missing=NONE_YET,
            draft_whole=whole.whole_of(world, seen, name),
            draft_mark=DRAFT,
        )
    slug = seen.record.task.slug
    draft = documents.document(
        f"draft-{slug}",
        text,
        documents.forge_of(seen.record),
        media=addresses.media_href(world, slug),
    )
    return Agreed(missing=NONE_YET, draft=draft, draft_mark=DRAFT)
