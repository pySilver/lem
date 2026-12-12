"""The machine's one line of the heavy test runs that wait for a place, and one look of a run in it.

The line is one for every repository on the machine, and it holds two kinds of run: the checks
of a landing, and a test run of a task's agent (`test`), which `lem fence` and `lem serial` put
in the line. Each kind has its own count of places (`load.slots` each, `Room`) and looks only at
the runs of its own kind (`ours`), so a test run is never behind a landing, nor a landing behind
a test run. Within a kind, a run another open task waits for (`wanted`) goes first, then the run
whose wait began first, then by the task and the repository, so that every run reads the same
first. A run starts when it is first of its kind and a place of its kind is free: its place and
its turn alone decide, and the machine's load decides no start. A run holds its place until it
ends or lends it while it waits for the serial lock (`app/landing/checks_lend.py`); a test run
that an agent started ends at its time limit of 30 minutes (`app/landing/checks_group.py`). A
stop that Lem makes ends the holder's command with the wait, so the count is one over only for
the seconds its holder takes to end; a kill of the waiting process alone, from outside Lem, keeps
it one over until the holder's command ends. The gate admits no new run while the count is at or
above its limit.
"""

from typing import Literal

from lem.model.landing.checks_said import Behind
from lem.records.base import Frozen

type Line = tuple[Entry, ...]


class Entry(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A run in the line: its task, the main checkout of its repository, when its wait began
    (seconds of the epoch), whether another open task of its repository waits for it, and
    whether it is a test run of a task's agent rather than a landing's checks. Its file writes
    every key, `wanted` and `test` also when they are false, so that each key the release before
    reads is there (AGENTS.md, the two-release rule)."""

    task: str
    repo: str
    since: float
    wanted: bool = False
    test: bool = False


class Room(Frozen, frozen=True, kw_only=True):
    """The places of one kind of run at one look: how many there are, and how many runs of that
    kind hold one."""

    places: int
    held: int


class Look(Frozen, frozen=True, kw_only=True):
    """One look of a run: it starts (`go`), or why it waits: `behind` the first in the line, or
    for a `place`, with how many are held."""

    go: bool
    reason: Literal["behind", "place"] | None = None
    behind: str | None = None
    behind_repo: str | None = None
    why: Behind | None = None
    held: int | None = None


def ours(line: Line, own: Entry) -> Line:
    """The runs of the line of the same kind as `own`, the test runs or the landings, first
    first."""
    return order(tuple(entry for entry in line if entry.test == own.test))


def order(entries: Line) -> Line:
    """The line, first first."""
    return tuple(
        sorted(
            entries,
            key=lambda entry: (
                not entry.wanted,
                entry.since,
                entry.task,
                entry.repo,
            ),
        )
    )


def why(first: Entry, own: Entry) -> Behind:
    """Why `first` goes before `own`, a run of its kind, in the line."""
    if first.wanted and not own.wanted:
        return "wanted"
    return "longer" if first.since < own.since else "first"


def look(line: Line, own: Entry, room: Room | None) -> Look:
    """One look of the run `own` at the line (the other runs that wait, `own` among them) and
    the places of its kind (`room`, None when the machine counts none): behind the first of its
    kind; for a place while every one of its kind is held; else it starts, and the caller takes
    its place under the same lock."""
    first = ours(line, own)[0]
    if first != own:
        other = None if first.repo == own.repo else first.repo
        return Look(
            go=False,
            reason="behind",
            behind=first.task,
            behind_repo=other,
            why=why(first, own),
        )
    if room is not None and room.held >= room.places:
        return Look(go=False, reason="place", held=room.held)
    return Look(go=True)
