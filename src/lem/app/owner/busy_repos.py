"""What the owner's "busy" does in one repository of the machine's board: the merge marks, then,
once the file says busy, the sweep of each task that goes alone by it
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, task 1; `busy.py`). The same "busy"
heard again from a joined machine, or tried again at a look of the board server's Inbox poll
(`addons/inbox/busy_retry.py`), writes no mark: it sweeps only each task that still owes the
owner something, wakes a task's session only when it changed the task, and binds no reach in a
repository where none does (`owed`; `docs/plans/2026-12-05-go-alone-review-fixes.md`, task 2;
`docs/plans/2026-12-05-go-alone-second-review-fixes.md`, task 2;
`docs/plans/2026-12-06-busy-line-names-what-was-left.md`, task 2)."""

from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.owner import busy_marks, busy_task
from lem.app.tasks.alone_one import Went
from lem.kernel.errors import Refusal
from lem.model.owner import owed as owing
from lem.records.base import Frozen
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.app.tasks.alone_reach import Reach
    from lem.records.busy import Busy

type Binder = Callable[[Path], Reach]


class Swept(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One repository after the word: the tasks it marked, the tasks that went alone by it, or
    that come back to the owner, and each task, or the repository, that it could not reach,
    with why."""

    checkout: str
    marked: tuple[str, ...] = ()
    went: tuple[Went, ...] = ()
    back: tuple[str, ...] = ()
    left: tuple[str, ...] = ()


def reached(checkout: Path, heard: Busy) -> Swept:
    """The repository with its marks written; with why, when it is no workspace of Lem's."""
    try:
        state = places.workspace(checkout).state
    except Refusal as refusal:
        return Swept(checkout=str(checkout), left=(refusal.why,))
    return Swept(checkout=str(checkout), marked=busy_marks.marked(state, heard))


def swept(reach: Reach, sweep: busy_task.Sweep) -> Swept:
    """Take each task that goes alone by "busy" by `sweep`: its questions, its picks, its wake;
    with each task it could not reach, and why."""
    found = tuple(
        sweep(reach, record) for record in busy_marks.going(reach.here.where.state)
    )
    return Swept(
        checkout=str(reach.here.where.checkout),
        went=tuple(one for one in found if isinstance(one, Went)),
        left=tuple(one for one in found if isinstance(one, str)),
    )


def sweep_of(one: Swept, bind: Binder, sweep: busy_task.Sweep) -> Swept:
    """The repository `one` swept by `sweep`, with its marks; as it is when it was not
    reached."""
    if one.left:
        return one
    reach = bind(Path(one.checkout))
    return replace(swept(reach, sweep), marked=one.marked)


def owed(checkout: Path, bind: Binder, now: Busy, home: Path) -> Swept:
    """The same "busy" `now` heard again in one repository: the sweep of each task that still
    owes the owner something, with no mark; with why, when it is no workspace of Lem's."""
    try:
        state = places.workspace(checkout).state
    except Refusal as refusal:
        return Swept(checkout=str(checkout), left=(refusal.why,))
    found = Swept(checkout=str(checkout))
    records = busy_marks.going(state)
    if not any(owing.owes(one, now) for one in records):
        return found
    return sweep_of(found, bind, busy_task.sweeping_owed(now, home))
