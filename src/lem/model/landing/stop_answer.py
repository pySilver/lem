"""The owner's answer to the stop after review rounds that keep leaving a must-fix
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, tasks 4 and 5): which answer the
stop takes now, and the record with his "repair once more" or his "merge with the findings
filed".

An answer names the round the stop waits on, task 2's number across the task
(`review_run.numbered`), which the hold's `why`, the Inbox message and the session's line name.
An answer for another round is `stale`, as `merge_asked.tip_why` refuses a merge asked for
another tip, so a late reply to round 3 answers nothing once round 4 stopped. While the rule
does not stop the task, every answer is refused; and while another hold comes first (a park, a
seat's block), an answer but a drop is refused too, as `lem land stop` is.

"Repair once more" keeps the answer against its round (`Landing.answers`), which ends the stop
(`review_run.stop`), and lifts the stop's hold. The limit of two rounds in a landing counts
only the rounds after it (`review_due.counted`), so the review's row names the read again,
which waits for the fix of the open must-fix (`stages/land-repair.md`, step 5); a must-fix in
that round makes the run one round longer, and the stop comes again. An open request that the
release before proposed with the stop's round on record gets a new round first
(`review_run.answered_after_proposal`).

"Merge with the findings filed" (`app/landing/stop_merge.py`) is refused for a round the release
before recorded with a count and no list of its must-fix (`unlisted`): such a round has nothing
to file. Once each item is written, committed and pushed, the answer keeps the tip it pushed and
the criteria's contract mark of that moment, the key of each reason on the list of the round
(`stop_list.py`) and the number of the owner's "who merges the task" decisions on record, which
ends the stop and lifts its hold (`merged`); the list stays as the round's write made it;
when a step fails, no answer is kept, the stop still holds, and its hold is written again with
the refusal in its `why` and a new `since` (`held_again`), so that the owner's Inbox gets a new
message. "Repair once more" after such a refusal keeps the items' commit on the branch, and the
places of the round's must-fix leave the record: the fix builder removes the item of each
must-fix it fixes, and `propose` misses none of them.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.criteria import contract
from lem.model.decisions import marks
from lem.model.landing import review_run, review_stop, stop_list, stop_merged
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing, StopAnswer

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
# The refusal of a merge answer, as the stop's hold says it after its first `why`.
REFUSED = (
    "{0}; the answer merge with the findings filed was refused, and nothing merged: {1}"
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
    proof: OwnerWord | None = None,
) -> Record:
    """The record with the owner's "repair once more" to the stop of round `number` at `now`,
    with the proof of his word that the answer took, the stop's hold lifted, and no place of a
    must-fix of that round, which a merge answer that the push refused filed as an item: the
    fix builder removes the item of each must-fix it fixes, including an item a builder
    committed after a hook refusal (`manual`)."""
    landing = record.landing or Landing()
    ids = must_ids(landing, number)
    kept = tuple(one for one in landing.filed if one.finding not in ids)
    answer = StopAnswer(
        round=number,
        answer="repair",
        at=now,
        kept_paths=repair_items(landing, number, kept, manual),
        proof=proof,
    )
    filed = replace(record, landing=replace(landing, filed=kept))
    return answered(filed, answer, REPAIRED.format(number))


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
    """The record with the owner's "merge with the findings filed" to the stop of round
    `number` at `now`, with the proof of his word that the answer took, which the grant of his
    approval copies (`stop_grant.granted`), the tip it pushed, the criteria's contract mark of
    now, his word of now that he reviews the task and the number of those words on record, the
    key of each reason on the list of the round (`stop_list.keys`), and the stop's hold lifted;
    its caller filed, committed and pushed each item first, and that push wrote Lem's own mark
    of a task that runs without him (`propose_push.recorded`), so his answer has seen it."""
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
    merge answer after the stop's own `why`, while the rule stops the task and no other hold
    comes first; else the record as it is."""
    found = review_run.stop(record.landing or Landing())
    if found is None or review_stop.refused(record) is not None:
        return record
    task = record.task
    first = review_stop.hold_of(task.slug, found, now)
    hold = replace(first, why=REFUSED.format(first.why, why))
    return replace(
        record,
        task=replace(task, hold=hold),
        journal=(
            *record.journal,
            StateNoted(at=now, status=task.status, hold="blocked", line=hold.why),
        ),
    )
