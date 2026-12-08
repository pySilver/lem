"""Who may lend a place while it waits for the repository's serial lock (`checks_lend.py`).

The process that waits for the lock is not the process that holds the place: a landing's serial
command is a `lem serial` of its own (`checks_run.serial_of`), and the browser level of Lem's own
test entry waits in the entry, a child of the landing's command; the place is held by the
landing's `lem` process (`checks_place.Held`). A wait lends only when nothing else of its run goes
on while it waits: when its own process holds the place (a `lem serial` that passed the gate
itself), or when the place's holder is a landing, whose commands run one after another and whose
test entry runs its levels one after another.

A landing's checks mark the environment of their commands with `LEM_LANDING`, which holds the
task and the run (`SLUG RUN`, `marked`); a sync's checks and the polish pass's check set none,
and `lem fence` takes it out of its command's environment. Under a landing, a `lem serial` lends
only when its own parent process holds the place, as a landing starts each serial command with no
shell; a `lem serial` that a shell line starts beside other tests lends nothing. Lem's test entry
lends the place of its nearest ancestor that holds one, on the mark. A project's whole-suite
command that starts Lem's test entry beside other tests is the one under-count left, accepted
(decision 14 of the plan 2026-12-08-test-runs-do-not-wait-behind-landings).
"""

import dataclasses
import os
from contextlib import contextmanager
from typing import TYPE_CHECKING

import psutil

from lem.app.landing.checks_gate import Gauges
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping
    from pathlib import Path

MARK = "LEM_LANDING"
# The task and the run (None when the step has none) of the landing the mark names.
type Marked = tuple[str, str | None]


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Lender:
    """A wait that may lend a place: the processes whose place it lends, nearest first, the
    task and the main checkout its lines of `places.log` name, the state folder and the run of
    a landing whose journal hears of the wait (None for a test run's own place), and the
    machine's gauges."""

    pids: tuple[int, ...]
    task: str
    repo: Path
    state: Path | None = None
    run: str | None = None
    gauges: Gauges = dataclasses.field(default_factory=Gauges)


def landing_of(environ: Mapping[str, str]) -> Marked | None:
    """The task and the run of the landing that `LEM_LANDING` names, or None when there is no
    mark, or it names no task."""
    words = environ.get(MARK, "").split() or [""]
    slug, *run = words
    if not places.SLUG.fullmatch(slug):
        return None
    return slug, next(iter(run), None)


def of_serial(
    environ: Mapping[str, str], workspace: places.Workspace, task: str
) -> Lender:
    """The lender of a `lem serial` of the task `task`: its own place, and under a landing its
    parent's, with the landing's task, run and journal."""
    landing = landing_of(environ)
    if landing is None:
        return Lender(pids=(os.getpid(),), task=task, repo=workspace.checkout)
    slug, run = landing
    return Lender(
        pids=(os.getpid(), os.getppid()),
        task=slug,
        repo=workspace.checkout,
        state=workspace.state,
        run=run,
    )


def of_entry(environ: Mapping[str, str], folder: Path) -> Lender | None:
    """The lender of Lem's test entry in `folder`: under a landing, the place of its nearest
    ancestor that holds one; None with no mark."""
    landing = landing_of(environ)
    if landing is None:
        return None
    slug, run = landing
    workspace = places.workspace(folder)
    above = tuple(process.pid for process in psutil.Process().parents())
    return Lender(
        pids=above, task=slug, repo=workspace.checkout, state=workspace.state, run=run
    )


@contextmanager
def marked(slug: str, run: str | None) -> Generator[None]:
    """`LEM_LANDING` in this process's environment, which the landing's commands inherit,
    while it is held; as it was after."""
    before = os.environ.get(MARK)
    words = (slug,) if run is None else (slug, run)
    os.environ[MARK] = " ".join(words)
    try:
        yield
    finally:
        if before is None:
            os.environ.pop(MARK, None)
        else:
            os.environ[MARK] = before
