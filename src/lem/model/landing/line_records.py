"""The records of the machine's one line of the runs that wait for a place: a run in it (`Entry`)
and the places of one kind of run at one look (`Room`).

They sit below both the order rule (`order.py`, `order_runs.py`), which takes them as facts, and
the line's look (`checks_line.py`), which asks the rule and names them again for its callers, so
that neither of the two imports the other's records and no import cycle forms.
"""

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
