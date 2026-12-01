"""The machine's one line of the heavy test runs that wait for a place, and one look of a run in it
(`land.line_order`, `line_why` and `gate_look` on `main`).

The line is one for every repository on the machine, and it holds two kinds of run: the checks
of a landing, and a test run of a task's agent (`test`), which `lem fence` and `lem serial` put
in the line. A landing goes before every test run, then a run another open task waits for
(`wanted`), then the run whose wait began first, then by the task and the repository, so that
every run reads the same first. A run starts when it is first, a place of the machine is free
(`Room`, `load.slots`), and the load is under the start number. The run holds its place for its
whole life, so the runs that go at one time never pass the places, whatever the load average of
the last minute, which shows a run only a minute after it started, says.
"""

from typing import Literal

from lem.model.landing.checks_said import Behind
from lem.records.base import Frozen

type Line = tuple[Entry, ...]
# The load average now and the start number under which a run starts; 0 is no gate.
type Levels = tuple[float, float]


class Entry(Frozen, frozen=True, kw_only=True):
    """A run in the line: its task, the main checkout of its repository, when its wait began
    (seconds of the epoch), whether another open task of its repository waits for it, and
    whether it is a test run of a task's agent rather than a landing's checks. A landing's entry
    leaves `test` out of its JSON, the form the release before reads."""

    task: str
    repo: str
    since: float
    wanted: bool = False
    test: bool = False


class Room(Frozen, frozen=True, kw_only=True):
    """The places of the machine at one look: how many there are, and how many runs hold one."""

    places: int
    held: int


class Look(Frozen, frozen=True, kw_only=True):
    """One look of a run: it starts (`go`), or why it waits: `behind` the first in the line, for
    a `place`, with the places and how many are held, or for the `load`."""

    go: bool
    reason: Literal["behind", "place", "load"] | None = None
    behind: str | None = None
    behind_repo: str | None = None
    why: Behind | None = None
    places: int | None = None
    held: int | None = None


def order(entries: Line) -> Line:
    """The line, first first."""
    return tuple(
        sorted(
            entries,
            key=lambda entry: (
                entry.test,
                not entry.wanted,
                entry.since,
                entry.task,
                entry.repo,
            ),
        )
    )


def why(first: Entry, own: Entry) -> Behind:
    """Why `first` goes before `own` in the line."""
    if own.test and not first.test:
        return "landing"
    if first.wanted and not own.wanted:
        return "wanted"
    return "longer" if first.since < own.since else "first"


def look(line: Line, own: Entry, levels: Levels, room: Room | None) -> Look:
    """One look of the run `own` at the line (the other runs that wait, `own` among them), the
    load and the start number (`levels`) and the machine's places (`room`, None when it counts
    none): behind the first; for a place while every one is held; for the load while it is at
    or above a start number; else it starts, and the caller takes its place under the same
    lock."""
    first = order(line)[0]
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
        return Look(go=False, reason="place", places=room.places, held=room.held)
    load, start = levels
    if start and load >= start:
        return Look(go=False, reason="load")
    return Look(go=True)
