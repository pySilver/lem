"""What `lem waiting` prints: each group of what waits for the owner, the lines of an open that
wait with no task (`lines`, oldest first), the board's rows and its stacks, what the list knows of
the sessions and the forge, last night's report, the parked tasks, and the count of the tasks that
wait and the lines (`project.cmd_waiting` on `main`). `lines` is a key beside the old ones, which
keep their names (AGENTS.md, two releases)."""

import msgspec

from lem.app.owner.entries import Entry, Keyed, Stacked
from lem.app.owner.line_looks import LineWaits
from lem.model.decisions.pending import Waits
from lem.records.base import Day, Frozen, Moment


class Known(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """Whether the task sessions are known, and why not."""

    known: bool
    said: str | None


class ForgeSeen(Frozen, frozen=True, kw_only=True):
    """When the board's server last looked at the forge, or why its look could not be read."""

    looked: Moment | None
    said: str | None = None


class NightReport(Frozen, frozen=True, kw_only=True):
    """The report of the last night: its day and its file."""

    date: Day
    path: str = msgspec.field(name="file")


class Waiting(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """Everything that waits for the owner, in its groups, and the board's rows and stacks."""

    breakers: tuple[Waits, ...]
    no_session: tuple[Entry, ...]
    stopped: tuple[Entry, ...]
    criteria: tuple[Entry, ...]
    held: tuple[Entry, ...]
    after_dropped: tuple[Entry, ...]
    blocked: tuple[Entry, ...]
    choices: tuple[Entry, ...]
    plans: tuple[Entry, ...]
    reviews: tuple[Entry, ...]
    pull_requests: tuple[Entry, ...]
    lines: tuple[LineWaits, ...]
    rows: tuple[Keyed, ...]
    tasks: tuple[Stacked, ...]
    sessions: Known
    forge: ForgeSeen
    night_report: NightReport | None
    parked: tuple[Entry, ...]
    count: int
