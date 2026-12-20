"""The proposal, refusal, review and documents an Inbox merge message is about: the merge agent's
review, and each event document of a pick by time that a line of the question names.

The question of what to repair, after the owner's Repair with no note, is a message of the kind
`merge` too, bound to the tip of his repair, with a key of its own (`model/owner/merges.py`,
`repair_key`); it asks his words alone, with no review, no document and no choice.
"""

from typing import TYPE_CHECKING

from lem.addons.inbox import merge_reasons
from lem.model.landing import repair_offer
from lem.model.owner import merge_calls, picked
from lem.model.owner.merges import repair_key

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts
    from lem.records.decisions import Taken
    from lem.records.landing.merge import Refused
    from lem.records.landing.propose import MergeRead

REVIEW = "the merge agent's review"
# What an attached event document is, as the pull request's text names it (`pr_events`).
EVENT = "the event of decision {0}"


def tip_of(found: RowFacts) -> str | None:
    """Bind any message about a merge to its full proposed tip."""
    landing = found.look.record.landing
    if found.row.kind == "merge" and landing and landing.proposed:
        return landing.proposed.tip
    return None


def repairs(found: RowFacts) -> bool:
    """Whether the row of `found` is the question of what to repair, not the merge
    question."""
    row = found.row
    return row.kind == "merge" and row.key == repair_key(row.task)


def refusal_of(found: RowFacts) -> Refused | None:
    """Only a refusal of the proposal in view holds its merge."""
    landing = found.look.record.landing
    refused = landing.refused if landing else None
    return refused if refused and refused.tip == tip_of(found) else None


def review_of(found: RowFacts, *, sent: bool = False) -> MergeRead | None:
    """Wait for the pull request edit before asking. A question already sent keeps its
    review through the edit. A conflict, refusal or unresolved merge needs its own note."""
    if repairs(found) or not tip_of(found):
        return None
    if found.row.conflict or refusal_of(found):
        return None
    landing = found.look.record.landing
    if sent and landing is not None and landing.intent is None:
        return merge_calls.review(found.look)
    return merge_calls.calling(found.look)


def identity(review: MergeRead | None) -> str | None:
    """A new review can change the question without a new proposed tip; his Repair binds to
    it (`repair_offer.identity`)."""
    return repair_offer.identity(review)


def documents(found: RowFacts) -> list[tuple[str, str]]:
    """What the merge message attaches, each with its name in the task's folder: the merge
    agent's review, then the event document of each pick by time that the question's lines of
    "Not green:" name (`events`)."""
    read = review_of(found)
    review = [(REVIEW, read.review)] if read and read.review else []
    return [*review, *events(found)]


def events(found: RowFacts) -> list[tuple[str, str]]:
    """The event document of each pick by time of the task whose name a reason of "Not green:"
    holds (`merge_reasons.not_green`, whose reason for such a pick tells the owner to read it),
    so that the question never points him to a file it does not carry."""
    record = found.look.record
    said = merge_reasons.not_green(record) or ""
    found_events = map(of, picked.picks(record.task))
    return [(what, name) for what, name in found_events if name in said]


def of(pick: Taken) -> tuple[str, str]:
    """What the event document of `pick` is, with its name in the task's folder."""
    return EVENT.format(pick.id), picked.document(pick)
