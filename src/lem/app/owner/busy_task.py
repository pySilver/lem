"""The sweep of the owner's "busy" on one task that goes alone by it: his answers taken, each
question that waits withdrawn with "No longer asked: you are busy", its pick, and the wake of its
live session (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1;
`app/tasks/alone_one.py`).

The sweep reads his replies in the Inbox first and writes after, and nothing else reads the
machine's word between the two. So its write reads `busy.json` again and takes nothing, no pick
and no withdrawal, when the word in force is no longer that "busy": a "back" said while the sweep
read his Inbox wins (`docs/plans/2026-12-05-go-alone-review-fixes.md`, question 1 of the plan
talk). What stays open is a "back" written between that read and the record's write: the wait
for the record's lock and one local write (an unmeasured estimate), a gap the task accepted
(decision 4).

The same "busy" heard again from a joined machine sweeps only a task that still owes the owner
something (`one_owed`, by `model/owner/owed.py`): a question of his open that the sweep takes, or
an effect still due, which runs alone, with no read of his replies, on the record read through
the release stop as the sweep reads it (`app/tasks/release.py`, `checked`), so that a task begun
two releases back runs no effect. A task that owes nothing is not read in the Inbox and not
written.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.tasks import alone_acts, alone_one, release
from lem.kernel.errors import Refusal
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


def one_swept(reach: Reach, record: Record, now: Busy, home: Path) -> Outcome:
    """The sweep of one task: what the word did, why it could not, or None for a task that
    does not go alone by "busy". A request somebody else wrote keeps its criteria's ask. The
    write takes nothing when the word in `home` is no longer `now`."""
    rule = alone.alone(record.task, now)
    if rule.by != "busy":
        return None
    slug = record.task.slug
    word = alone_word.Word(
        said=alone_word.BUSY, at=now.at, criteria_his=rule.criteria_his
    )
    try:
        return alone_one.gone(reach, slug, word, partial(still, home, now))
    except Refusal as refusal:
        return f"{slug}: {refusal.why}"


def one_owed(reach: Reach, record: Record, now: Busy, home: Path) -> Outcome:
    """The same "busy" heard again on one task: the sweep when a question of his that it takes
    is open; the run of its due effects alone when only an effect is due, refused for a task
    the release stop holds; None when it owes nothing or does not go alone by "busy"."""
    if not owed.owes(record, now):
        return None
    rule = alone.alone(record.task, now)
    if owed.asked(record, criteria_his=rule.criteria_his):
        return one_swept(reach, record, now, home)
    slug = record.task.slug
    try:
        failed = alone_acts.ran(reach, release.checked(reach.here.where.state, slug))
    except Refusal as refusal:
        return f"{slug}: {refusal.why}"
    return alone_one.Went(task=slug, changed=False, due=failed)


def sweeping(now: Busy, home: Path) -> Sweep:
    """The sweep of "busy" `now` on each task, as `lem owner busy` runs it."""
    return partial(one_swept, now=now, home=home)


def sweeping_owed(now: Busy, home: Path) -> Sweep:
    """The sweep of the same "busy" `now` heard again, on each task that still owes him."""
    return partial(one_owed, now=now, home=home)
