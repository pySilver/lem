"""The owner's word on one task, written in one write of its record: "go alone" (with its stop at
the plan or not), "with me", and the sweep of his "busy"
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1).

"go alone" keeps the word with its moment (`mode`, `mode_since`), writes the owner's merge mark
when the task has none (`merge_mark.py`, with the why "go alone"), takes back a skip of the
personas' read while the criteria still wait for an approval (`model/criteria/skip.py`
`gone_alone`), withdraws each question that waits, and takes their picks
(`model/asks/alone_picks.py`), but each that his own words in his Inbox answer; the sweep of
"busy" does the same but for the criteria of a request somebody else wrote, which wait for his
yes. "with me" keeps the word and clears nothing: the picks and the mark stay. The sweep of
"busy" writes no word: the mark when none, and the questions. A word whose moment is not newer
than the task's word changes nothing, and takes the picks None, so a reply read twice writes
nothing twice. A word that is newer but leaves the record as it was writes nothing either, and
takes the picks `()`: the sweep of "busy" on a task with no question that waits, or the same
"busy" heard again over a question his own words answer, which stays open. The sweep tells the
two apart, since a typed or newer "busy" wakes the task's session also when its record stays as
it was (`docs/plans/2026-12-05-go-alone-second-review-fixes.md`, task 2). A task that ended
takes no word.

The stop after the plan follows the word on the record the write changes, under its lock
(`docs/plans/2026-12-06-later-go-alone-runs-to-a-pull-request.md`, task 1). "go alone, plan only"
on a task with a stop keeps that stop as it is, the open's or his word's; on a task with none it
sets the stop and marks it as his word's (`plan_only_word`), unless the plan was committed when
the word was read (`plan_committed`), where it works as "go alone" and sets no stop. "go alone"
with no "plan only" clears a stop his word set, so the task runs to a pull request, and keeps a
stop of the open. "with me" and the sweep of "busy" change neither. `Word.stopped` tells, from
the record before and after the write, what the word did to the stop.

A merge call on record (the landing's intent, or GitHub's queue that took it) or a merge GitHub
confirmed refuses "go alone" before any write: the merge went its way, and the word would change
nothing (criterion 3; decision 1 of the task). The check runs on the record the write changes,
under its lock, so the order with the merge's own write is the lock's.
"""

from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.asks import alone_picks
from lem.model.criteria import skip
from lem.model.decisions import book
from lem.model.task import merge_mark
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime

    from lem.records.record import Record
    from lem.records.task import Task

type Said = Literal["alone", "with-me", "busy"]
type Picks = tuple[alone_picks.Pick, ...]
# The write of a word as `app/decisions/writing.py` takes it, None for no write, and the picks it
# takes.
type Making = tuple[Callable[[Record], Record] | None, Picks | None]
ALONE: Said = "alone"
WITH_ME: Said = "with-me"
BUSY: Said = "busy"


class Stop(Frozen, frozen=True, kw_only=True):
    """What a word did to the stop after the plan: his "plan only" worked as "go alone"
    (`taken`), the word cleared the stop his "go alone, plan only" set (`cleared`), or a stop
    the task had stays after it (`stays`)."""

    taken: bool = False
    cleared: bool = False
    stays: bool = False


class Word(Frozen, frozen=True, kw_only=True):
    """A word of the owner's on a task: which, when he said it, whether he said "plan only"
    with it (`plan_only`, as he said it), whether the task's plan was committed, or the task is
    on the fast track, when the word was read (`plan_committed`), and whether its criteria still
    wait for his yes (`criteria_his`, under "busy")."""

    said: Said
    at: Moment
    plan_only: bool = False
    plan_committed: bool = False
    criteria_his: bool = False

    def stop_on(self, task: Task) -> tuple[bool, bool]:
        """The stop after the plan after this "go alone" on the task, as `plan_only` and
        `plan_only_word`: a stop stays as it is under "plan only", and goes under a bare "go
        alone" only when his word set it; "plan only" on a task with no stop sets one of his
        word's, unless the plan was committed."""
        if task.plan_only:
            if self.plan_only or not task.plan_only_word:
                return True, task.plan_only_word
            return False, False
        stops = self.plan_only and not self.plan_committed
        return stops, stops

    def stopped(self, before: Task, after: Task) -> Stop:
        """What this word did to the stop after the plan, read from the task before and after
        its one write; nothing for "with me" and the sweep of "busy"."""
        if self.said != ALONE:
            return Stop()
        return Stop(
            taken=self.plan_only and not after.plan_only,
            cleared=before.plan_only_word and not after.plan_only,
            stays=before.plan_only and after.plan_only,
        )


def refused(record: Record) -> Refusal | None:
    """The refusal of "go alone" on a task whose merge went its way: a call on record, or a
    merge GitHub confirmed; None otherwise."""
    landing, slug = record.landing, record.task.slug
    if landing is None:
        return None
    fix = f"lem land next {slug} says how it ended"
    if landing.merged is not None:
        why = f"{slug}: GitHub merged it, so go alone changes nothing"
        return Refusal("merged", why, fix)
    if landing.intent is None and landing.accepted is None:
        return None
    why = (
        f"{slug}: a merge call is already on its way to GitHub, or in its merge queue, and Lem "
        "does not take it back, so go alone changes nothing"
    )
    return Refusal("merge-on-its-way", why, fix)


def newer(task: Task, word: Word) -> bool:
    """Whether the word is newer than the task's own. A sweep of "busy" carries the moment of
    the busy word, which writes no word on the task, so it reads the record it writes as
    `model/owner/alone.busy_holds` does: a "with me" said after the busy word stops it."""
    since = task.mode_since
    return since is None or word.at > since


def worded(task: Task, word: Word) -> Task:
    """The task with the word kept: the mode, its moment, and the stop after the plan
    (`Word.stop_on`)."""
    if word.said == WITH_ME:
        return replace(task, mode="with-owner", mode_since=word.at)
    if word.said == BUSY:
        return task
    plan_only, plan_only_word = word.stop_on(task)
    return replace(
        task,
        mode=ALONE,
        mode_since=word.at,
        plan_only=plan_only,
        plan_only_word=plan_only_word,
    )


def went(
    record: Record,
    word: Word,
    now: datetime,
    held: frozenset[str] = alone_picks.NONE_HELD,
) -> tuple[Record, Picks | None]:
    """The record after the word, and the questions Lem took for the owner, but those in
    `held`, which his own words answer; None as the picks when the word is not newer than the
    task's, and `()` with the record as it was when a newer word changes nothing on it.
    Refused for a task that ended, and for "go alone" on a task whose merge went its way."""
    book.writable(record.task)
    refusal = refused(record) if word.said == ALONE else None
    if refusal is not None:
        raise refusal
    if not newer(record.task, word):
        return record, None
    after = replace(record, task=worded(record.task, word))
    if word.said == WITH_ME:
        return after, ()
    if word.said == ALONE:
        reason = ("you said go alone", ALONE)
        after = merge_mark.marked(after, merge_mark.GO_ALONE, word.at)
    else:
        reason = ("you are busy", BUSY)
        after = merge_mark.marked(after, merge_mark.busy_why(word.at), word.at)
    if not word.criteria_his:
        after = replace(after, task=skip.gone_alone(after.task))
    after, picks = alone_picks.taken(
        after, reason, now, criteria_stays=word.criteria_his, held=held
    )
    if after == record:
        return record, ()
    return after, picks


def making(
    record: Record,
    *,
    word: Word,
    now: datetime,
    held: frozenset[str] = alone_picks.NONE_HELD,
) -> Making:
    """The write of the word on the record as it is, as `app/decisions/writing.py` takes it,
    and the picks it takes; each question in `held` stays open. A word that changes nothing
    writes nothing: None as the picks when it is not newer, `()` when it leaves the record as
    it was."""
    after, picks = went(record, word, now, held)
    if picks is None:
        return None, None
    if after == record:
        return None, ()
    return (lambda _same: after), picks
