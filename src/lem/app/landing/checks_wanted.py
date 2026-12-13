"""The read for the mark of the runs of the line another open task waits for (`land.waited_for`
and `line_wanted` on `main`): a task queued after it, or a task blocked because the base is red,
whose `after` names the repair it waits for. Each repository's records are read at each look of a
landing, so that a task queued after the entries were made counts at the next look, and the order
rule makes the mark from them (`order.decide`, its part `order_runs.py`); a test run's look reads
none, since a task waits only for a landing and a test run looks only at the test runs. And the
look itself (`gate_look` on `main`).
"""

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import checks_queue
from lem.kernel.errors import Refusal
from lem.model.landing import checks_line, checks_said, order, order_runs
from lem.records.base import Frozen
from lem.store import places, survey

if TYPE_CHECKING:
    from lem.records.record import Record

# The readable records of a repository, and the folder of each task whose record does not read.
type Read = tuple[tuple[Record, ...], tuple[str, ...]]


def waited_for(state: Path) -> Read:
    """The readable records of the repository whose state folder is `state`, from which the
    order rule makes what its tasks wait for, and the folder of each task whose record does not
    read, which waits for none."""
    records, unread = survey.records(state)
    folders = [state / "tasks" / slug for slug in unread]
    return records, tuple(map(str, folders))


def marked(
    line: tuple[checks_line.Entry, ...], own: checks_line.Entry
) -> tuple[tuple[checks_line.Entry, ...], tuple[str, ...]]:
    """The line of a look of the run `own`, in its order, with what did not read: for a landing,
    each landing's entry marked `wanted` by the order rule when another open task of its
    repository waits for it, from the records read now, once for each repository; for a test
    run, as its files hold it, with no task record read, since a task waits only for a landing
    and a test run looks only at the test runs. What did not read: a repository whose state does
    not (the checkout moved or is gone), whose entries count as wanted by no task for this look,
    and the folder of a task whose record does not, which waits for no task. The run's own
    repository that does not read refuses the run, as every step does."""
    if own.test:
        return line, ()
    read, unread = repositories(line, own)
    return in_line(line, read), unread


def in_line(
    line: tuple[checks_line.Entry, ...], read: tuple[order_runs.Repository, ...]
) -> tuple[checks_line.Entry, ...]:
    """The entries of `line`, in its order, each with the mark the order rule gives it from the
    records of `read`. The rule marks a run by its task, its repository and its kind alone, so
    two runs alike in those read the same mark."""
    runs = order_runs.Runs(line=line, read=read)
    steps = order.decide(order.Facts(runs=runs)).runs()
    marks = {alike(entry): entry.wanted for entry, _ in steps}
    return tuple(
        msgspec.structs.replace(entry, wanted=marks[alike(entry)]) for entry in line
    )


def alike(entry: checks_line.Entry) -> tuple[str, str, bool]:
    """What the mark of a run reads of it: its task, its repository and its kind."""
    return entry.task, entry.repo, entry.test


def repositories(
    line: tuple[checks_line.Entry, ...], own: checks_line.Entry
) -> tuple[tuple[order_runs.Repository, ...], tuple[str, ...]]:
    """The readable records of each repository of `line`, read now, once for each, and what did
    not read (`read_of`)."""
    unread: list[str] = []
    repos = sorted({entry.repo for entry in line})
    read = tuple(
        order_runs.Repository(repo=repo, records=read_of(repo, own, unread))
        for repo in repos
    )
    return read, tuple(unread)


def read_of(repo: str, own: checks_line.Entry, unread: list[str]) -> tuple[Record, ...]:
    """The readable records of `repo`; what of it did not read goes into `unread`: the
    repository, or the folder of each task whose record does not read."""
    try:
        found, left = waited_for(places.workspace(Path(repo)).state)
    except Refusal:
        if repo == own.repo:
            raise
        unread.append(repo)
        return ()
    unread.extend(left)
    return found


class Seen(Frozen, frozen=True, kw_only=True):
    """One look of a run: what it says, the repositories whose state did not read, and the
    run's place among the runs of its kind in the line, from 1."""

    look: checks_line.Look
    unread: tuple[str, ...] = ()
    position: int

    def admitted(self) -> None:
        """Name on standard error each state or task folder that the look which lets the run
        start did not read: its landings counted as wanted by no task."""
        for place in self.unread:
            sys.stderr.write(
                f"Lem omitted {place} at the load gate: it does not read, so its "
                "landings counted as wanted by no task.\n"
            )

    def wait(self, load: float, slots: int) -> checks_said.Wait:
        """Why the run waits, from this look, with the load now, which the wait records and
        which decides nothing, and the places of its kind when the machine counts them
        (`slots`): the place and the turn decide."""
        look = self.look
        return checks_said.Wait(
            load=load,
            places=slots or None,
            held=look.held,
            behind=look.behind,
            behind_repo=look.behind_repo,
            why=look.why,
            unread=self.unread,
        )

    def full(self, held: int) -> Seen:
        """This look, when the take found `held` places of its kind held at that moment, none
        free (a lend ended since the look, `checks_place.taken`): the run waits for a place."""
        look = checks_line.Look(go=False, reason="place", held=held)
        return msgspec.structs.replace(self, look=look)


def seen(folder: Path, own: checks_queue.Own, room: checks_line.Room | None) -> Seen:
    """One look of the run `own`, under the hold of `load.lock`: the line now, read whole, and
    whether it starts, with the places of its kind (`room`, None when the machine counts none);
    its position counts only the runs of its kind, as the look does. A landing's look marks the
    landings another task waits for (`wanted`); a test run's look reads no task record, and the
    entries stay as their files hold them."""
    line, unread = marked(checks_queue.live(folder, own), own.entry)
    me = line[-1]
    look = checks_line.look(line, me, room)
    position = checks_line.ours(line, me).index(me) + 1
    return Seen(look=look, unread=unread, position=position)
