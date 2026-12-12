"""Which runs of the line another open task waits for (`land.waited_for` and `line_wanted` on
`main`): a task queued after it, or a task blocked because the base is red, whose `after` names
the repair it waits for. Read from each repository's records at each look of a landing, so
that a task queued after the entries were made counts at the next look; a test run's look reads
none, since a task waits only for a landing and a test run looks only at the test runs. And the
look itself (`gate_look` on `main`).
"""

import sys
from itertools import chain
from pathlib import Path

import msgspec

from lem.app.landing import checks_queue
from lem.kernel.errors import Refusal
from lem.model.landing import checks_line, checks_said
from lem.model.task import red_base
from lem.records.base import Frozen
from lem.store import places, survey

# The tasks waited for, and what did not read.
type Read = tuple[frozenset[str], tuple[str, ...]]


def waited_for(state: Path) -> Read:
    """The tasks another open task of the repository whose state folder is `state` waits for:
    the `after` of each queued task, and of each task blocked because the base is red; and
    the folder of each task whose record does not read, which waits for none."""
    records, unread = survey.records(state)
    waits = map(red_base.after_of, records)
    folders = [state / "tasks" / slug for slug in unread]
    return frozenset(chain.from_iterable(waits)), tuple(map(str, folders))


def wanted(
    line: tuple[checks_line.Entry, ...], own: checks_line.Entry
) -> tuple[tuple[checks_line.Entry, ...], tuple[str, ...]]:
    """Each landing's entry marked `wanted` when another open task of its repository waits for
    it, read now, once for each repository (a task waits for a landing, never for a test run),
    and what did not read: a repository whose state does not (the checkout moved or is gone),
    whose entries count as wanted by no task for this look, and the folder of a task whose
    record does not, which waits for no task. The run's own repository that does not read
    refuses the run, as every step does."""
    unread: list[str] = []
    repos = sorted({entry.repo for entry in line})
    named = {repo: read_of(repo, own, unread) for repo in repos}
    marked = tuple(
        msgspec.structs.replace(
            entry, wanted=not entry.test and entry.task in named[entry.repo]
        )
        for entry in line
    )
    return marked, tuple(unread)


def marked(
    line: tuple[checks_line.Entry, ...], own: checks_line.Entry
) -> tuple[tuple[checks_line.Entry, ...], tuple[str, ...]]:
    """The line of a look of the run `own`, with what did not read: for a landing, marked by
    `wanted`; for a test run, as its files hold it, with no task record read, since a task waits
    only for a landing and a test run looks only at the test runs."""
    if own.test:
        return line, ()
    return wanted(line, own)


def read_of(repo: str, own: checks_line.Entry, unread: list[str]) -> frozenset[str]:
    """What the tasks of `repo` wait for; what of it did not read goes into `unread`: the
    repository, or the folder of each task whose record does not read."""
    try:
        found, left = waited_for(places.workspace(Path(repo)).state)
    except Refusal:
        if repo == own.repo:
            raise
        unread.append(repo)
        return frozenset()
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
