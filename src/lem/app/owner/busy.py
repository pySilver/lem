"""`lem owner busy` and `lem owner back`: the owner's word on every task of the machine, in each
repository its board shows (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criteria
7 and 8, task 1).

"busy" first writes the owner's merge mark on every task that did not end and has none, with the
why "busy since ...", and only then the file (decision 2 of the task): no task goes alone by the
file before it has the mark, so no merge of the agent's can take it in between, and a stop before
the file leaves only marks, the safe side. Then, for each task that goes alone by it, the sweep
takes his replies, withdraws each question that waits with "No longer asked: you are busy",
takes their picks and wakes the task's live session; the criteria's ask of a request somebody
else wrote stays (`busy_repos.py`). Each run of "busy" while the file says busy runs the sweep,
also one whose moment is not newer than the file's: each step is safe to run twice, so a second
run finishes what a stopped first run left (decision 6 of the task). "back" writes the file:
each task that went alone only by "busy" asks him again, and the marks and the picks stay.

The sweep of a "busy" that wrote the file, or of the owner's typed `lem owner busy` whatever the
file says, wakes the live session of each task it sweeps, also a task whose record it leaves as it
was, as one with no question that waits; so a second typed command wakes the session that a
stopped first one did not, also in the same whole second. A "busy" that did not write the file,
from his Inbox or a joined machine, wakes only a task whose record the sweep changed
(`docs/plans/2026-12-05-go-alone-second-review-fixes.md`, task 2, decision 2).

The same "busy" is swept again at each look of the board server's Inbox poll while the Inbox
runs (`addons/inbox/busy_retry.py`; `docs/plans/2026-12-06-busy-line-names-what-was-left.md`,
criterion 3), and, when a joined machine holds it too, at each look of the two
(`docs/plans/2026-12-05-go-alone-review-fixes.md`, criterion 2): no mark and no write of the file,
only the sweep of each task that goes alone by it and still owes him a question or an effect
(`busy_repos.owed`), so a question that stayed open because the Inbox did not answer is taken
later; it wakes a task's session only when it changed the task. After "back", nothing is swept
again: a question that the sweep could not take stays his.

The line of "busy" names each task the sweep left, with why, and each repository it could not
reach (`busy_left.py`; `docs/plans/2026-12-06-busy-line-names-what-was-left.md`, criterion 1).
"""

from typing import TYPE_CHECKING

from lem.app.owner import busy_left, busy_task
from lem.app.owner.busy_marks import going
from lem.app.owner.busy_repos import Binder, Swept, reached, sweep_of
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.owner import alone
from lem.records.base import Frozen, Moment
from lem.store import busy, places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.busy import Busy


BACK = "The owner is back: each task that went alone only because he was busy asks him again."


class Heard(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The word in force after the owner's, since when, the machine that heard it first, whether
    the file was written, and each repository of the machine's board."""

    word: str
    since: Moment
    machine: str
    written: bool
    repositories: tuple[Swept, ...]


def heard_of(now: Busy, found: tuple[Swept, ...], *, written: bool) -> Heard:
    """What the command says of the word in force and each repository."""
    return Heard(
        word=now.word,
        since=now.at,
        machine=now.machine,
        written=written,
        repositories=found,
    )


def untouched(now: Busy, checkouts: tuple[Path, ...]) -> Heard:
    """What the command says when the word changed nothing in any repository."""
    found = tuple(Swept(checkout=str(checkout)) for checkout in checkouts)
    return heard_of(now, found, written=False)


def busied(
    home: Path,
    checkouts: tuple[Path, ...],
    heard: Busy,
    bind: Binder,
    *,
    typed: bool = False,
) -> Heard:
    """The owner is busy: the marks in each repository, then the file, then the sweep while the
    file says busy. A word not newer than the file's writes no mark of its own: while the file
    says busy, the marks and the sweep run by the file's word; while it says back, nothing
    runs, so an old "busy" read late marks no task. The sweep wakes each task's live session
    also when it leaves its record as it was, after a write of the file or for the owner's
    typed command (`typed`)."""
    before = busy.read(home)
    if before is not None and heard.at <= before.at:
        if before.word != "busy":
            return untouched(before, checkouts)
        heard = before
    found = tuple(reached(checkout, heard) for checkout in checkouts)
    now, written = busy.said(home, heard)
    if now.word == "busy":
        found = tuple(
            sweep_of(one, bind, busy_task.sweeping(now, home, wakes=typed or written))
            for one in found
        )
    return heard_of(now, found, written=written)


def came_back(checkout: Path, before: Busy | None, now: Busy) -> Swept:
    """The repository with each task that went alone by "busy" before and asks him now."""
    try:
        state = places.workspace(checkout).state
    except Refusal as refusal:
        return Swept(checkout=str(checkout), left=(refusal.why,))
    back = tuple(
        one.task.slug
        for one in going(state)
        if alone.alone(one.task, before).by == "busy"
        and not alone.alone(one.task, now).alone
    )
    return Swept(checkout=str(checkout), back=back)


def backed(home: Path, checkouts: tuple[Path, ...], heard: Busy) -> Heard:
    """The owner is back: the file, and in each repository the tasks that come back to him."""
    before = busy.read(home)
    now, written = busy.said(home, heard)
    found = tuple(came_back(checkout, before, now) for checkout in checkouts)
    return heard_of(now, found, written=written)


def line_of(said: Busy, done: Heard) -> str:
    """The line for the owner after his word `said`: "busy" in force with each task it left,
    "back" in force, or that a word older than the one in the file changes nothing."""
    since = clock.minute(done.since)
    if done.word != said.word:
        return (
            f"The owner's {said.word} of {clock.minute(said.at)} is older than his "
            f"{done.word} of {since}, and changes nothing."
        )
    if done.word == "back":
        return BACK
    return busy_left.line(since, done.repositories)
