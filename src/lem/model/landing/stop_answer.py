"""The owner's answer to the stop after review rounds that keep leaving a must-fix. The stop takes
an answer only for the round that waits (`review_run.numbered`), so a late reply cannot answer
the next stop. While another hold comes first, only a drop passes.

A repair answer lifts the hold and restarts the review count (`review_due.counted`); another
must-fix stops the task again. When its fix builder commits nothing, the Repair ends with the
builder's reason, and the stop's hold comes back with it (`ended`). A merge answer needs the
list of findings, and is recorded only after the items are written, committed and pushed, with
the tip, contract, reason keys and review count he saw.

A failure keeps the stop and renews the hold with the refusal, so that the Inbox asks again
(`held_again`). A later repair leaves the items for the builder to remove as it fixes them.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.decisions import marks
from lem.model.landing import review_run, review_stop, stop_list, stop_merged
from lem.model.task import span_forms, spans
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing, StopAnswer
from lem.records.landing.repair import RepairEnded

if TYPE_CHECKING:
    from lem.records.base import Moment, Sha
    from lem.records.landing.record import StopWord
    from lem.records.landing.review import Filed, Reviewed
    from lem.records.owner_word import OwnerWord
    from lem.records.record import Record

REPAIRED = (
    "the owner answered repair once more at round {0}: one fix and one more round"
)
MERGED = (
    "the owner answered merge with the findings filed at round {0}: its must-fix are "
    "backlog items, pushed at {1}"
)
# The end of his Repair whose fix builder committed nothing, as the stop's hold says it.
NOTHING = "the fix builder of the owner's Repair at round {0} committed nothing: {1}"
# The refusal of a merge answer, as the stop's hold says it after its first `why`.
REFUSED = (
    "the answer merge with the findings filed was refused, and nothing merged: {0}"
)
type Paths = tuple[str, ...]


def refused(record: Record, number: int, answer: StopWord) -> Refusal | None:
    """Why the stop takes no `answer` for the round `number` now: the rule does not stop the
    task, the stop waits on another round, or another hold of the task comes first, as
    `lem land stop` refuses it (`review_stop.refused`), which a drop passes as every drop of the
    owner does (`table.held_refusal`)."""
    task = record.task
    slug = task.slug
    found = review_run.stop(record.landing or Landing())
    if found is None:
        return Refusal(
            "no-stop",
            f"{slug} has no stop after review rounds that waits for the owner's answer",
            f"lem land next {slug} names the landing's step",
        )
    if found.round != number:
        return Refusal(
            "stale",
            f"the answer names round {number}, and the stop of {slug} waits on round "
            f"{found.round}: an answer to another round answers nothing",
            review_stop.hold_of(slug, found, task.since).fix,
        )
    return None if answer == "drop" else review_stop.refused(record)


def unlisted(record: Record, review: Reviewed, number: int) -> Refusal | None:
    """Why the must-fix of round `number` cannot be filed: the release before recorded the
    round with their count and no list of them, so no item can be written for any."""
    count, slug = review.counts.must_fix, record.task.slug
    if review.must or not count:
        return None
    named = review.review or "its review's file in the task's folder"
    return Refusal(
        "unlisted",
        f"round {number} left {count} must-fix, which the release of Lem before this one "
        f"recorded with no place in the code ({named}): none of them can be filed as a "
        "backlog item",
        f"the owner answers repair or drop: lem land answer {slug} --round {number} "
        "repair|drop",
    )


def answered(record: Record, answer: StopAnswer, line: str) -> Record:
    """The record with the owner's `answer` to the stop, its line in the journal, and the
    stop's hold lifted; its caller took `refused` first."""
    task = record.task
    landing = record.landing or Landing()
    lifted = None if review_stop.waiting(task) else task.hold
    entry = StateNoted(at=answer.at, status=task.status, line=line)
    return replace(
        record,
        task=replace(task, hold=lifted),
        landing=replace(landing, answers=(*landing.answers, answer)),
        journal=(*record.journal, entry),
    )


def repaired(
    record: Record,
    number: int,
    now: Moment,
    *,
    manual: Paths = (),
    heard: tuple[OwnerWord, str | None] | None = None,
) -> Record:
    """The record with the owner's "repair once more" to the stop of round `number` at `now`,
    with his proof and note (`heard`), the stop's hold lifted, and no place of a must-fix of
    that round that a refused merge answer filed as an item: the fix builder removes the item
    of each must-fix it fixes, also one a builder committed after a hook refusal (`manual`)."""
    landing = record.landing or Landing()
    ids = must_ids(landing, number)
    kept = tuple(one for one in landing.filed if one.finding not in ids)
    answer = StopAnswer(
        round=number,
        answer="repair",
        at=now,
        kept_paths=repair_items(landing, number, kept, manual),
    )
    if heard is not None:
        answer = replace(answer, proof=heard[0], note=heard[1])
    filed = replace(record, landing=replace(landing, filed=kept))
    return answered(filed, answer, REPAIRED.format(number))


def ended(record: Record, why: str, now: Moment) -> Record:
    """The record with the newest Repair at the stop ended at `now` with no commit for the fix
    builder's reason `why`, its open span ended, and the stop's hold back with that reason."""
    made = ended_answer(record, RepairEnded(at=now, why=why))
    number = (made.landing or Landing()).answers[-1].round
    return held_with(made, NOTHING.format(number, why), now)


def ended_answer(record: Record, gone: RepairEnded) -> Record:
    """The record with its newest answer, a Repair, ended as `gone` says, and the open span
    of its fix builder ended at the same moment."""
    landing = record.landing or Landing()
    newest = replace(landing.answers[-1], ended=gone)
    answers = (*landing.answers[:-1], newest)
    made = replace(record, landing=replace(landing, answers=answers))
    at = spans.open_at(made.task.spans, "builder", span_forms.REVIEW_FIX_JOB)
    return made if at is None else spans.closed(made, at, gone.at)


def repair_items(
    landing: Landing, number: int, kept: tuple[Filed, ...], manual: Paths
) -> Paths:
    """The items the refused merge wrote and no other finding uses."""
    checked = landing.checked
    recorded = () if checked is None else checked.items_after
    written = set(recorded).union(manual)
    written.difference_update(one.path for one in kept)
    review = review_run.rounds(landing)[number - 1]
    filed = stop_merged.filed(landing, review) + manual
    return tuple(path for path in dict.fromkeys(filed) if path in written)


def must_ids(landing: Landing, number: int) -> frozenset[str]:
    """The id of each must-fix of the review of round `number` that its merge answer files
    (`stop_merged.to_file`): those it listed, and the must-fix of each file whose lowered bars
    it does not hold that none of them names."""
    review = review_run.rounds(landing)[number - 1]
    return frozenset(one.id for one in stop_merged.to_file(review))


def merged(
    record: Record,
    number: int,
    now: Moment,
    tip: Sha,
    proof: OwnerWord | None = None,
) -> Record:
    """Record his merge answer and proof for `number` and lift the stop. File, commit and push
    first so the answer sees the mark the push gives an autonomous task
    (`propose_push.recorded`). The grant copies his proof.
    """
    answer = StopAnswer(
        round=number,
        answer="merge",
        at=now,
        tip=tip,
        contract=contract.mark(record.task),
        review_seen=record.task.owner_review,
        listed=stop_list.keys(record.landing or Landing(), number),
        review_count=marks.reviews(record.task),
        proof=proof,
    )
    return answered(record, answer, MERGED.format(number, tip[:9]))


def held_again(record: Record, why: str, now: Moment) -> Record:
    """The record with the stop's hold written again since `now`, with the refusal `why` of a
    merge answer after the stop's own `why` (`held_with`)."""
    return held_with(record, REFUSED.format(why), now)


def held_with(record: Record, said: str, now: Moment) -> Record:
    """The record with the stop's hold written again since `now`, with `said` after the stop's
    own `why`, while the rule stops the task and no other hold comes first; else the record as
    it is."""
    found = review_run.stop(record.landing or Landing())
    if found is None or review_stop.refused(record) is not None:
        return record
    task = record.task
    first = review_stop.hold_of(task.slug, found, now)
    hold = replace(first, why=f"{first.why}; {said}")
    return replace(
        record,
        task=replace(task, hold=hold),
        journal=(
            *record.journal,
            StateNoted(at=now, status=task.status, hold="blocked", line=hold.why),
        ),
    )
