"""The list of every reason the pull request is not green at the review's stop
(`docs/plans/2026-12-10-stop-merge-answer-merges-once.md`, task 1): what the stop's question
shows the owner, and what his answer "merge with the findings filed" approves beside the
must-fix (`stop_grant.granted`).

Lem writes it once for each stopped round, in the write of the round that makes the stop
(`app/landing/review_changes.recorded`), before any answer, so that the Inbox message and a
Merge typed in the session read the same list. Its reasons are the ones the proposal would give
at that moment (`green.found`), each with its key and its words: the careful reasons of the
proposal (`propose_careful.recorded`) from the record, the change's edits of Lem's settings that
the round's write reads and the world's feature, so that the `fast` reason of a careful task on
the fast track is on the list with the proposal's key; and the `branch.one_lab` of the settings,
as `propose` takes it. A later write of the same round's hold (`lem land stop`, the hold of a
refused answer, `stop_answer.held_again`) keeps the first list, and a round with no list (one
that a build of `main` before the list recorded) gets none later: his answer to it approves the
must-fix only.

Both places of his answer show the list in the same words (`said`): the Inbox message
(`addons/inbox/stop_parts.py`) and the stop's one line in the session
(`app/landing/review_stop.told`), so that a Merge typed in the session approves no reason the
line did not show him.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import green, green_words, propose_careful, review_run
from lem.records.decisions import Taken
from lem.records.landing.record import Landing, Listed, StopList

if TYPE_CHECKING:
    from lem.model.landing.careful import Edits
    from lem.model.landing.world import World
    from lem.records.landing.propose import ReasonKey
    from lem.records.record import Record


def made(record: Record, world: World, edits: Edits) -> tuple[Listed, ...]:
    """Every reason the pull request is not green now, with its key and its words, as the
    proposal of the tip of `world` would give them with the change's settings `edits`."""
    careful = propose_careful.recorded(record, edits, world.feature)
    found = green.found(record, careful, world, world.rules.one_lab)
    return tuple(Listed(key=reason.key, text=reason.text) for reason in found)


def kept(record: Record, world: World, edits: Edits) -> Record:
    """The record with the list of the round the stop waits on, when the rule stops the task
    and no list of that round is on record; else the record as it is."""
    landing = record.landing or Landing()
    found = review_run.stop(landing)
    if found is None or of_round(landing, found.round) is not None:
        return record
    listed = StopList(
        round=found.round, reasons=made(record, world, edits), at=world.now
    )
    stopped = replace(landing, stop_lists=(*landing.stop_lists, listed))
    return replace(record, landing=stopped)


def of_round(landing: Landing, number: int) -> StopList | None:
    """The list of the stop of round `number`, numbered across the task; None when that
    round wrote none."""
    return next((one for one in landing.stop_lists if one.round == number), None)


def current(landing: Landing) -> StopList | None:
    """The list of the stop that waits for the owner's answer now; None with no stop, or
    for a round that wrote none."""
    found = review_run.stop(landing)
    return None if found is None else of_round(landing, found.round)


def keys(landing: Landing, number: int) -> tuple[ReasonKey, ...] | None:
    """The key of each reason on the list of round `number`, which his merge answer keeps;
    None when that round wrote none."""
    listed = of_round(landing, number)
    if listed is None:
        return None
    return tuple(reason.key for reason in listed.reasons)


def said(record: Record, listed: StopList | None) -> tuple[str, ...]:
    """Each reason but the must-fix on the list `listed`, in its order, on one line: a decision
    of Lem's as "decision N, taken by WHO: PICK", any other in its own words; none with no
    list. The must-fix has its own words in each place, with its places in the code."""
    reasons = () if listed is None else listed.reasons
    return tuple(filter(None, (reason_of(record, one) for one in reasons)))


def reason_of(record: Record, listed: Listed) -> str | None:
    """One reason of the list on one line; None for the must-fix, and for a key whose words
    another reason says."""
    key = listed.key
    if key.kind == "must-fix" or listed.text is None:
        return None
    decision = decided(record, key.subject) if key.kind == "decision" else None
    if decision is None:
        return one_line(listed.text)
    taken = green_words.taken_by(decision)
    return f"decision {decision.id}, taken by {taken}: {one_line(decision.chose)}"


def decided(record: Record, subject: str | None) -> Taken | None:
    """The decision of the record whose id a reason's key names as its subject."""
    found = (
        one
        for one in record.task.decisions
        if isinstance(one, Taken) and str(one.id) == subject
    )
    return next(found, None)


def one_line(text: str) -> str:
    """`text` on one line, its spaces and line breaks one space each."""
    return " ".join(text.split())
