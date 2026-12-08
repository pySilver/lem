"""Which runs of the line another open task waits for (`land.waited_for` and `line_wanted` on
`main`): a task queued after it, or a task blocked because the base is red, whose `after` names
the repair it waits for. Read from each repository's records at each look, so that a task
queued after the entries were made counts at the next look; and the look itself (`gate_look`
on `main`).
"""

import math
import sys
from itertools import chain
from pathlib import Path

import msgspec

from lem.app.landing import checks_queue
from lem.kernel.errors import Refusal
from lem.model.landing import checks_line, checks_said, checks_spacing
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

    def wait(self, levels: checks_line.Levels, slots: int) -> checks_said.Wait:
        """Why the run waits, from this look: the load and the start number (`levels`), the
        places of its kind when the machine counts them (`slots`), and the whole seconds left
        until the next start of a landing when it waits for its turn."""
        load, start = levels
        look = self.look
        left = None if look.left is None else math.ceil(look.left)
        return checks_said.Wait(
            load=load,
            start=start,
            places=slots or None,
            held=look.held,
            behind=look.behind,
            behind_repo=look.behind_repo,
            why=look.why,
            unread=self.unread,
            after=look.after,
            starts_in=left,
        )


def seen(
    folder: Path,
    own: checks_queue.Own,
    levels: checks_line.Levels,
    room: checks_line.Room | None,
    gap: checks_line.Look | None = None,
) -> Seen:
    """One look of the run `own`, under the hold of `load.lock`: the line now, read whole, and
    whether it starts, with the places of its kind (`room`, None when the machine counts none)
    and the gap since the last start of a landing (`gap`, `checks_spacing.turned`); its position
    counts only the runs of its kind, as the look does."""
    line, unread = wanted(checks_queue.live(folder, own), own.entry)
    me = line[-1]
    look = checks_spacing.turned(line, me, levels, room, gap)
    position = checks_line.ours(line, me).index(me) + 1
    return Seen(look=look, unread=unread, position=position)
