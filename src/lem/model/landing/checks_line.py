"""The machine's one line of the heavy test runs that wait for a place, and one look of a run in it.

The line is one for every repository on the machine, and it holds two kinds of run: the checks
of a landing, and a test run of a task's agent (`test`), which `lem fence` and `lem serial` put
in the line. Each kind has its own count of places (`load.slots` each, `Room`) and looks only at
the runs of its own kind (`ours`), so a test run is never behind a landing, nor a landing behind
a test run. Within a kind, a run another open task waits for (`wanted`) goes first, then the run
whose wait began first, then by the task and the repository, so that every run reads the same
first. A run starts when it is first of its kind and a place of its kind is free: its place and
its turn alone decide, and the machine's load decides no start. The order rule decides the order
and the start (`order.decide`, its part `order_runs.py`): `ours` and `look` ask it and take
their old result from its steps, and the records of the line, `Entry` and `Room`, sit below the
rule (`line_records.py`) and are named here again for the callers. A run holds its place until it
ends or lends it while it waits for the serial lock (`app/landing/checks_lend.py`); a test run
that an agent started ends at its time limit of 30 minutes (`app/landing/checks_group.py`). A
stop that Lem makes ends the holder's command with the wait, so the count is one over only for
the seconds its holder takes to end; a kill of the waiting process alone, from outside Lem, keeps
it one over until the holder's command ends. The gate admits no new run while the count is at or
above its limit.
"""

from types import MappingProxyType
from typing import Literal

from lem.model.landing import line_records, order, order_runs, order_step
from lem.model.landing.checks_said import Behind
from lem.records.base import Frozen

# The records of the line, which sit below the rule, named here again for the runs and the gate
# that make, read and count the entries.
Entry = line_records.Entry
Room = line_records.Room
type Line = line_records.Line
# The why of a run's step that waits behind the first of its kind, as the look names it.
WHYS: MappingProxyType[str, Behind] = MappingProxyType(
    {"wanted": "wanted", "longer": "longer", "first": "first"}
)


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
    first, in the order of the rule's steps."""
    runs = order_runs.Runs(line=line, own=own)
    steps = order.decide(order.Facts(runs=runs)).runs()
    return tuple(entry for entry, _ in steps if entry.test == own.test)


def look(line: Line, own: Entry, room: Room | None) -> Look:
    """One look of the run `own` at the line (the other runs that wait, `own` among them) and
    the places of its kind (`room`, None when the machine counts none), as the rule gives its
    step: behind the first of its kind; for a place while every one of its kind is held; else it
    starts, and the caller takes its place under the same lock."""
    step = step_of(line, own, room)
    first = step.first
    if first is not None:
        other = None if first.repo == own.repo else first.repo
        return Look(
            go=False,
            reason="behind",
            behind=first.task,
            behind_repo=other,
            why=WHYS[step.why],
        )
    if step.step == "place":
        return Look(go=False, reason="place", held=step.held)
    return Look(go=True)


def step_of(line: Line, own: Entry, room: Room | None) -> order_step.Step:
    """The rule's step of the run `own`: the first of the steps whose run is `own`, as two equal
    entries read the same first."""
    runs = order_runs.Runs(line=line, own=own, room=room)
    steps = order.decide(order.Facts(runs=runs)).runs()
    return next(step for entry, step in steps if entry == own)
