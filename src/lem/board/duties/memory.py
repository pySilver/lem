"""What the board server keeps of each workspace between two ticks of its duties, in memory
only: the files hold the truth, and a server that starts again starts with none of this.

For each workspace: when it last looked at the forge and pruned, every task's record as its
duties last parsed it (`survey.Parsed`), each bookkeeping of a pull
request the forge ended that ran, each duty that failed with when (it waits RETRY before its next
try), the merges and the cleanups this server runs (and the last failure of each cleanup, said
once), the runs at the front of the merge line it started (`front.py`) with when, the line of
each merge's end, the problems its board shows (`serve.Workspace.forge`, `failed`, `pruned` and
`session_problem` on `main`), why the last try at each pull request's text that waits failed
(`text.py`), and when the traceback of each fault of a duty last went to the server's log.
Beside them, the problem of each loop of the server's life whose last step failed, which every
board shows.

The gate of the server's merges (`Gate`, the plan fresh-lem-after-each-merge, task 4): one lock
over every workspace, which a merge's start and the server's stop route (`own.stop`) both take,
so that no merge starts between the stop route's look at the merges and the stop. While a merge
of the server runs, the stop route refuses the stop; once it accepts one, no merge starts. While
the server's install is not the one the switch of Lem's home folder names (`install.unnamed`,
asked once at the server's start and at each look of `handover.py`), no merge starts either: such
a server hands its board over and runs no merge meanwhile.
"""

import threading
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

from lem.store.survey import Parsed

if TYPE_CHECKING:
    from pathlib import Path
    from subprocess import Popen

    from lem.app.owner.forge import Look

# How long a duty that failed waits before its next try. A guess (2026-11-21): long beside a
# tick, so a call to agterm that is refused or gets no answer for some minutes does not run a
# command every tick, and short beside the owner's day. The board names a failed start when
# the task is queued, or shows a "no session" row for a task that needs its session.
RETRY_SECONDS = 300
RETRY = timedelta(seconds=RETRY_SECONDS)
# How often a failure that comes again writes its traceback to the server's log, in seconds. A
# guess: one fault that never ends writes 24 tracebacks a day, whatever its words.
TRACE_EVERY = 3600.0

type Key = tuple[str, ...]
# A run at the front of the merge line that this server started (`front.py`), and when.
type FrontRun = tuple[Popen[bytes], datetime]


@dataclass
class Gate:
    """Whether the server may start a merge: not once its stop route accepted a stop, nor while
    its install is not the one the switch names (`unnamed` says why); with how many stops its
    stop route refused for a merge that ran."""

    lock: threading.Lock = field(default_factory=threading.Lock)
    stopping: bool = False
    unnamed: str | None = None
    refused: int = 0


@dataclass
class Traces:
    """When the traceback of each failure last went to the server's log, and how many
    failures of it came since with none."""

    at: dict[str, float] = field(default_factory=dict)
    since: dict[str, int] = field(default_factory=dict)

    def due(self, key: str, now: float) -> int | None:
        """How many failures of `key` came since its last traceback, when one is due at the
        moment `now` (monotonic seconds); else None, and this failure is counted."""
        last = self.at.get(key)
        if last is not None and now - last < TRACE_EVERY:
            self.since[key] = self.since.get(key, 0) + 1
            return None
        self.at[key] = now
        return self.since.pop(key, 0)


@dataclass(kw_only=True)
class Kept:
    """What the server keeps of one workspace between ticks."""

    looked: datetime | None = None
    look: Look | None = None
    pruned: datetime | None = None
    records: Parsed = field(default_factory=Parsed)
    done: set[Key] = field(default_factory=set)
    failed: dict[Key, datetime] = field(default_factory=dict)
    merging: dict[str, threading.Thread] = field(default_factory=dict)
    fronts: dict[str, FrontRun] = field(default_factory=dict)
    cleaning: dict[str, threading.Thread] = field(default_factory=dict)
    unclean: dict[str, str] = field(default_factory=dict)
    said: dict[str, str] = field(default_factory=dict)
    problems: dict[str, str] = field(default_factory=dict)
    texts: dict[str, str] = field(default_factory=dict)
    traces: Traces = field(default_factory=Traces)
    gate: Gate = field(default_factory=Gate)

    merge_lock: threading.Lock = field(default_factory=threading.Lock)

    def start_merge(self, slug: str, thread: threading.Thread) -> bool:
        """Start one merge per task, none while the server's gate is shut."""
        with self.gate.lock, self.merge_lock:
            if self.gate.stopping or self.gate.unnamed is not None:
                return False
            current = self.merging.get(slug)
            if current is not None and current.is_alive():
                return False
            thread.start()
            self.merging[slug] = thread
            return True

    def start_clean(self, slug: str, thread: threading.Thread) -> bool:
        """Start one cleanup in the workspace, none while a cleanup still runs."""
        with self.merge_lock:
            if any(run.is_alive() for run in self.cleaning.values()):
                return False
            thread.start()
            self.cleaning[slug] = thread
            return True

    def cleans(self) -> bool:
        """Whether a cleanup of this server runs now in the workspace."""
        with self.merge_lock:
            return any(run.is_alive() for run in self.cleaning.values())

    def due(self, key: Key, now: datetime) -> bool:
        """Whether the duty `key` may run now: it never failed, or RETRY has passed since."""
        failed = self.failed.get(key)
        return failed is None or now - failed >= RETRY

    def owed(self, key: Key, now: datetime) -> bool:
        """Whether the duty `key`, done once for good, is still to do, and may run now."""
        return key not in self.done and self.due(key, now)

    def ended(self, key: Key, now: datetime, *, ran: bool) -> None:
        """Keep how the duty `key` ended: a failure waits RETRY, a run forgets it."""
        if ran:
            self.failed.pop(key, None)
        else:
            self.failed[key] = now

    def running(self) -> frozenset[str]:
        """The tasks whose merge this server runs now."""
        with self.merge_lock:
            return frozenset(
                slug for slug, run in self.merging.items() if run.is_alive()
            )


@dataclass
class Memory:
    """The server's memory of every workspace, by its main checkout."""

    kept: dict[Path, Kept] = field(default_factory=dict)
    loops: dict[str, str] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)
    gate: Gate = field(default_factory=Gate)

    def of(self, checkout: Path) -> Kept:
        """What the server keeps of the workspace of `checkout`, made at its first tick with
        the server's one gate."""
        with self.lock:
            return self.kept.setdefault(checkout, Kept(gate=self.gate))

    def merges(self) -> frozenset[str]:
        """The tasks whose merge this server runs now, in every workspace."""
        with self.lock:
            every = tuple(self.kept.values())
        return frozenset().union(*(kept.running() for kept in every))

    def stop_refusal(self) -> str | None:
        """The line of the stop route's refusal while a merge of the server runs; else None,
        and from then on the server starts no merge."""
        with self.gate.lock:
            running = self.merges()
            if running:
                self.gate.refused += 1
                named = ", ".join(sorted(running))
                return f"it runs the merge of {named}, so it does not stop now"
            self.gate.stopping = True
            return None

    def named(self, unnamed: str | None) -> None:
        """Keep why the server's install is not the one the switch names, or None while it
        is: the gate refuses each merge while it is not."""
        with self.gate.lock:
            self.gate.unnamed = unnamed

    def problems_of(self, checkout: Path) -> tuple[str, ...]:
        """The problems the workspace's board shows now: a loop of the server whose last step
        failed, which every board shows, and a look or a duty of the workspace that failed."""
        with self.lock:
            loops = tuple(self.loops.values())
        return (*loops, *self.of(checkout).problems.values())

    def looped(self, name: str, problem: str | None) -> None:
        """Keep the problem of the loop `name` of the server, or forget it."""
        with self.lock:
            if problem is None:
                self.loops.pop(name, None)
            else:
                self.loops[name] = problem

    def loop_problem(self, name: str) -> str | None:
        """The problem of the loop `name`, while its last step failed."""
        with self.lock:
            return self.loops.get(name)


MEMORY = Memory()
