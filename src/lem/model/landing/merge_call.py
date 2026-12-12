"""The forge's merge call: its intent, its method, and the one commit's subject and body
(`main:land.merge_locked`, `squash_body`).

`branch.history = "squash"` lands the branch as one commit with the subject of the builder's
report, and a body that lists the task's decisions and the line of who gave the merge its word
(`merge_decided.merged_by`), then the line of a merge on a base a safe read covered, and last
names the task;
`"keep"` lands the branch's own commits (a rebase on the forge), which take no subject. A feature
is always one squashed commit, whose body lists its parts too.
"""

from typing import TYPE_CHECKING, Literal

from lem.model.landing import (
    feature,
    feature_said,
    merge_decided,
    merge_lines,
    mergeread,
)
from lem.records.base import Frozen, Sha
from lem.records.landing.merge import MergeIntent
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.merge_asked import Asked
    from lem.model.landing.world import World
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record

# How the forge lands the branch: one squashed commit, or its own commits replayed.
type Method = Literal["squash", "rebase"]


class Merging(Frozen, frozen=True, kw_only=True):
    """The merge to call: its intent, the forge's method, and the one commit's subject and
    body (a squash's; a rebase lands the branch's own commits)."""

    intent: MergeIntent
    method: Method
    subject: str
    body: str


def moved_line(landing: Landing, world: World) -> str | None:
    """The line of a merge on a base that a safe read of the merge agent covered, for the
    one commit's body; None on the checks' own base."""
    read = mergeread.latest(landing, world.base_tree)
    if read is None or read.base_call != "safe":
        return None
    # The call has already passed the check for a run on the proposed tip.
    ran = landing.checked.base if landing.checked else world.base  # pragma: no mutate
    bases = (ran, world.base)
    # A safe read always gives its reason.
    why = read.why or ""  # pragma: no mutate
    return merge_lines.base_line(world.rules.base, bases, why)


def word_of(landing: Landing, asked: Asked) -> OwnerWord | None:
    """The owner's word a call goes on: the proof of his own word, or, for his standing merge
    carried out, the proof his approval on record keeps; None for the merge agent's."""
    standing = landing.standing
    if asked.standing and standing is not None:
        return standing.proof
    return asked.proof


def said_of(landing: Landing, intent: MergeIntent) -> str | None:
    """The line of who gave the merge of `intent` its word, as the pull request's text shows
    it after the merge (`merge_decided.merged_by`)."""
    standing = landing.standing
    approved = None if standing is None else standing.at
    return merge_decided.merged_by((intent.by, intent.via), intent.proof, approved)


def squash_body(record: Record, world: World, intent: MergeIntent) -> str:
    """The body of the one commit of a squash of `intent`: the task's decisions and the line
    of who gave the merge its word, the line of a merge on a base a safe read covered, a
    feature's parts, and the task."""
    landing = record.landing or Landing()
    decided = merge_decided.block(record.task.decisions)
    said = said_of(landing, intent)
    return merge_lines.squash_body(
        record.task.slug,
        moved_line(landing, world),
        "\n\n".join(part for part in (decided, said) if part) or None,
        parts=feature_said.lines(world),
    )


def merging(record: Record, world: World, asked: Asked, tip: Sha) -> Merging:
    """The call `asked` for of the proposed `tip`: its intent, with the owner's word it goes
    on (`word_of`), and a squash with the report's subject and a body that lists the task's
    decisions and the line of who gave the merge its word and names the task, with the line of
    a merge on a base a safe read covered between, and a feature's parts; or a rebase that
    keeps the branch's commits."""
    # The merge requires an open pull request before it builds the call.
    event = world.pull.queue_event if world.pull else None  # pragma: no mutate
    before = event.id if event else ""
    intent = MergeIntent(
        tip=tip,
        by=asked.by,
        via=asked.via,
        at=world.now,
        queue_before=before,
        proof=word_of(record.landing or Landing(), asked),
    )
    if not feature.squashes(world):
        return Merging(intent=intent, method="rebase", subject="", body="")
    body = squash_body(record, world, intent)
    # The request must have a subject before it can build a squash call.
    subject = asked.subject or ""  # pragma: no mutate
    return Merging(intent=intent, method="squash", subject=subject, body=body)
