"""The sweep of the owner's "busy" on one task that goes alone by it: his answers taken, each
question that waits withdrawn with "No longer asked: you are busy", its pick, and the wake of its
live session (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1;
`app/tasks/alone_one.py`).

The sweep reads his replies in the Inbox first and writes after, and nothing else reads the
machine's word between the two. So its write reads `busy.json` again and takes nothing, no pick
and no withdrawal, when the word in force is no longer that "busy": a "back" said while the sweep
read his Inbox wins (`docs/plans/2026-12-05-go-alone-review-fixes.md`, question 1 of the plan
talk); and the write reads it once more under the task's lock, so a "back" said while the write
waited for that lock wins too (`app/tasks/alone_way.py`;
`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, task 2). What stays open is a "back"
written after that last read and before the record's one local write.

The sweep of a typed or newer "busy" wakes the live session of each task it sweeps, also one
whose record it leaves as it was, as a task with no question that waits (`sweeping`, with
`wakes`; `docs/plans/2026-12-05-go-alone-second-review-fixes.md`, task 2). The same "busy" heard
again from a joined machine, or tried again at each look of the board server's Inbox poll while
the Inbox runs (`addons/inbox/busy_retry.py`), sweeps only a task that still owes the owner
something (`one_owed`, by `model/owner/owed.py`), and wakes its session only when it changed the
task: a question of his open that the sweep takes, or an effect still due, which runs alone
(`app/tasks/alone_due.py`), with no read of his replies, on the record read through the release
stop as the sweep reads it (`app/tasks/release.py`, `checked`), so that a task begun two releases
back runs no effect, and wakes the session when the run cleared one. An effect that fails again
wakes nothing, so a look of the joined machines or of the Inbox every few seconds does not wake
the session at each look while his Inbox does not answer. A task that owes nothing is not read in
the Inbox, not written and not woken.

A task whose read of his replies, before the write, gives no answer (`Unanswered`: a call that
timed out, or words no port reads; `alone_unanswered.taken`) is left with why, as a refusal of the
Inbox leaves it, and the sweep goes on with the next task; the line of `lem owner busy` names it
(`app/owner/busy_left.py`). A due effect whose run alone gives no answer stays due on `Went.due`
and is tried again (`alone_due.effects_ran`). A wake that gives no answer after the write leaves
the task as went, with why on `Went` (`alone_unanswered.woke`)
(`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, task 1).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import alone_due, alone_one, alone_unanswered, alone_way
from lem.kernel import errors
from lem.model.owner import alone, owed
from lem.model.task import alone_word
from lem.store import busy

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.tasks.alone_reach import Reach
    from lem.records.busy import Busy
    from lem.records.record import Record

# The sweep of one task: what the word did, why it could not, or None.
type Outcome = alone_one.Went | str | None
type Sweep = Callable[[Reach, Record], Outcome]


def still(home: Path, now: Busy) -> bool:
    """Whether the owner's word in force on the machine, in Lem's home folder `home`, is still
    the "busy" `now`."""
    found = busy.read(home)
    if found is None:
        return False
    return (found.word, found.at) == (now.word, now.at)


def one_swept(
    reach: Reach, record: Record, now: Busy, home: Path, *, wakes: bool = False
) -> Outcome:
    """The sweep of one task: what the word did, why it could not, or None for a task that
    does not go alone by "busy". A request somebody else wrote keeps its criteria's ask. The
    write takes nothing when the word in `home` is no longer `now`. With `wakes`, the task's
    live session is woken also when the sweep leaves its record as it was."""
    rule = alone.alone(record.task, now)
    if rule.by != "busy":
        return None
    slug = record.task.slug
    word = alone_word.Word(
        said=alone_word.BUSY, at=now.at, criteria_his=rule.criteria_his
    )
    way = alone_way.Way(holds=partial(still, home, now), wakes=wakes)
    try:
        return said_on(reach, slug, word, way)
    except errors.Refusal as refusal:
        return f"{slug}: {refusal.why}"


def said_on(
    reach: Reach, slug: str, word: alone_word.Word, way: alone_way.Way
) -> Outcome:
    """The word on the task `slug`, the `way` the sweep writes it: why it could not, when the
    read of his replies before the write gave no answer; what it did otherwise."""
    replies = alone_unanswered.taken(reach, slug, word)
    if isinstance(replies, str):
        return replies
    return alone_one.gone(reach, slug, word, way.given(replies))


def one_owed(reach: Reach, record: Record, now: Busy, home: Path) -> Outcome:
    """The same "busy" heard again on one task: the sweep when a question of his that it takes
    is open, which wakes the session only when it changes the record; the run of its due
    effects alone when only an effect is due (`alone_due.effects_ran`); None when it owes
    nothing or does not go alone by "busy"."""
    if not owed.owes(record, now):
        return None
    rule = alone.alone(record.task, now)
    if owed.asked(record, criteria_his=rule.criteria_his):
        return one_swept(reach, record, now, home)
    return alone_due.effects_ran(reach, record)


def sweeping(now: Busy, home: Path, *, wakes: bool) -> Sweep:
    """The sweep of "busy" `now` on each task, as `lem owner busy` runs it; with `wakes`, for a
    typed or newer "busy", each task's live session is woken also when its record stays as it
    was."""
    return partial(one_swept, now=now, home=home, wakes=wakes)


def sweeping_owed(now: Busy, home: Path) -> Sweep:
    """The sweep of the same "busy" `now` heard again, on each task that still owes him."""
    return partial(one_owed, now=now, home=home)
