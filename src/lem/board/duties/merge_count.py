"""The approved tasks that wait when a server merge calls the forge."""

from typing import TYPE_CHECKING

from lem.app.owner import forge, releases
from lem.board import merge_look
from lem.board.duties import forge_look, merge_line
from lem.kernel import clock, errors
from lem.model.landing import merge_front, phases
from lem.records.holds import Parked, ReleaseHold
from lem.store import survey

if TYPE_CHECKING:
    from lem.board.duties.context import Duty
    from lem.model.owner.looks import MergeBasis
    from lem.records.landing import merge
    from lem.records.record import Record


type Records = tuple[Record, ...]


def eligible(record: Record, look: forge.Look, basis: MergeBasis) -> bool:
    """Whether an approval is still in the merge line."""
    if (
        isinstance(record.task.hold, Parked | ReleaseHold)
        or phases.settled(record) is not None
    ):
        return False
    if merge_front.waits(record):
        return True
    approved = merge_look.server_merges(record, basis)
    return approved and not forge.conflicts(look, record)


def waited(duty: Duty, slug: str, intent: merge.MergeIntent) -> merge_line.Waited:
    """The count and names of the other approved tasks at this call."""
    records, unread = survey.records(duty.state)
    for warning in survey.warnings(duty.state, unread):
        duty.say(warning)
    behind = behind_at(duty, slug, releases.with_stops(records))
    return merge_line.Waited(
        at=clock.now(),
        task=slug,
        tip=intent.tip,
        by=intent.by,
        waiting=len(behind),
        behind=behind,
        unread=unread,
    )


def behind_at(duty: Duty, slug: str, records: Records) -> tuple[str, ...]:
    """The approved tasks besides the one at the forge."""
    look = forge_look.current(duty)
    bases = merge_look.bases_of(duty.here, records)
    return tuple(
        one.task.slug
        for one in records
        if one.task.slug != slug and eligible(one, look, bases.for_task(one))
    )


def at_call(duty: Duty, slug: str, intent: merge.MergeIntent) -> None:
    """Record the current line while the landing still holds both merge locks."""
    try:
        merge_line.noted(duty.state, waited(duty, slug, intent))
    except (OSError, errors.Refusal, errors.Fault) as error:
        duty.say(f"the merge count for {slug} could not be recorded: {error}")
