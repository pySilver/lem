"""The owner's answer to the stop after review rounds that keep leaving a must-fix
(`docs/plans/2026-12-07-review-rounds-stop-after-three.md`, task 4): which answer the stop takes
now, and the record with his "repair once more".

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
(`review_run.repaired`).

The answer "merge with the findings filed" is task 5's; until it is built, `merge_refused` refuses
it.
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.landing import review_run, review_stop
from lem.records.journal.task import StateNoted
from lem.records.landing.record import Landing, StopAnswer

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.landing.record import StopWord
    from lem.records.record import Record

REPAIRED = (
    "the owner answered repair once more at round {0}: one fix and one more round"
)


def refused(record: Record, number: int, answer: StopWord) -> Refusal | None:
    """Why the stop takes no `answer` for the round `number` now: the rule does not stop the
    task, the stop waits on another round, or another hold of the task comes first, which a
    drop passes as every drop of the owner does (`table.held_refusal`)."""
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
    if answer != "drop" and task.hold and review_stop.waiting(task) is None:
        return Refusal(
            "held",
            f"{slug} holds another hold, which comes before the stop's",
            f"lem land next {slug} names the way on",
        )
    return None


def merge_refused(slug: str, number: int) -> Refusal:
    """The refusal of the answer "merge with the findings filed", which task 5 of the plan
    builds; until then the owner answers repair or drop."""
    return Refusal(
        "merge-unbuilt",
        f"the answer merge with the findings filed is not built yet for {slug}",
        f"the owner answers repair or drop: lem land answer {slug} --round {number} "
        "repair|drop",
    )


def repaired(record: Record, number: int, now: Moment) -> Record:
    """The record with the owner's "repair once more" to the stop of round `number` at `now`,
    and with the stop's hold lifted; its caller took `refused` first."""
    task = record.task
    landing = record.landing or Landing()
    answer = StopAnswer(round=number, answer="repair", at=now)
    lifted = None if review_stop.waiting(task) else task.hold
    entry = StateNoted(at=now, status=task.status, line=REPAIRED.format(number))
    return replace(
        record,
        task=replace(task, hold=lifted),
        landing=replace(landing, answers=(*landing.answers, answer)),
        journal=(*record.journal, entry),
    )
