"""`lem fence`: a test run of a task's agent waits in the machine's one line of the gate, takes a
place of the test runs, then runs, and gives its own exit.

The plugin's hook holds a test run of a task's agent and offers the agent the same line with
`lem fence -- ` before the test (`hooks/load_fence.py`). The run joins the line as a test run
(`checks_gate.Gate` with `test`), behind the test runs that wait before it and no landing, and
tells its wait on standard error (`checks_tellers.Spoken`). First of the test runs in the line,
with a place of the test runs free, it takes the place, runs the
command in a group of its own with every descriptor its shell passed and the place's
(`checks_group.exited` with `keep_fds`), and frees the place when the command ends; its exit is
the command's. Past its time limit of 30 minutes (`checks_group.LIMIT`) the run stops the
command and every process of its group, says so on standard error and exits with
`checks_group.LIMITED`, so the test counts as failed and its place is free. Inside a run that
holds a place (`lem serial -- lem fence -- TEST`) it runs at once and takes no second place, and
its time is the holder's: it has no limit of its own, nor under a command of Lem's own checks
(`procs.MARK`), also on a machine that counts no places (`limit_of`). Its command runs without the
mark of a landing's commands (`checks_lender.MARK`), so that a `lem serial` or a test entry
under a fence lends no place while it waits for the serial lock (`checks_lend.py`). Inside the
command that a `lem fence` or `lem serial` of a Codex worker runs in that worker's write profile
(`seat_profile.held`), it runs at once: the run outside holds the place, and nothing inside the
profile can write Lem's home.

The agent stops the wait with a term to the background command: the run leaves the line and
exits as the signal says, and no other run waits for it. A stop of the background command may
end the shell above the run and not the run itself (`harness/claude-code.md`, "run-in-background"),
so the run keeps the processes above it at its start, and after each step of its pause between
two looks (`checks_gate.TICK`) it leaves the line when one of them no longer runs
(`checks_signs.ended`), with the exit of a hang-up and one line on standard error that says the
test did not run: a check of its parent alone misses an outer shell that ends while an inner
shell, the run's parent, still waits for it. A run started with a shell's `&` ends so at the
first step of its pause after the shell that ran the `&` exits.
"""

import contextlib
import dataclasses
import os
import signal
import sys
from typing import TYPE_CHECKING

import psutil

from lem.adapters import seat_profile
from lem.app.landing import (
    checks_gate,
    checks_group,
    checks_lender,
    checks_place,
    checks_signs,
    checks_tellers,
)
from lem.kernel import folders, procs
from lem.kernel.errors import Refusal
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from pathlib import Path

# The task of a test run outside a task's session.
NO_TASK = "no task"
# The signal whose exit a run gives when a process above it is gone.
GONE = signal.SIGHUP
# What a run says when a process above it is gone, as its agent reads it.
GONE_LINE = (
    "lem fence: the shell that started this run ended while it waited, so the test did not run;"
    " start the line again as a background command of the agent, not with a shell `&`"
)


def words_of(words: Sequence[str]) -> tuple[str, ...]:
    """The command's words, past a leading `--`; a call with none is refused."""
    leading = words[:1] == ("--",)
    found = tuple(words[1:] if leading else words)
    if not "".join(found).strip():
        raise Refusal(
            "fence-call",
            "lem fence takes the test command to run, and this call gives none",
            "lem fence -- COMMAND ..., or one quoted line for the shell",
        )
    return found


def slug_of(environ: Mapping[str, str]) -> str:
    """The task of the session, `LEM_TASK` when it is a task's name, else `NO_TASK`."""
    slug = environ.get("LEM_TASK", "").strip()
    return slug if places.SLUG.fullmatch(slug) else NO_TASK


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Watched:
    """One step of the pause between two looks of a run, after which its wait stops, with
    `GONE_LINE` on standard error, when a process above it no longer runs."""

    above: tuple[psutil.Process, ...]
    sleep: Callable[[float], None]

    def __call__(self, seconds: float) -> None:
        """Pause, then stop the wait as a hang-up would when a process above is gone, and say
        so."""
        self.sleep(seconds)
        if any(map(checks_signs.ended, self.above)):
            sys.stderr.write(f"{GONE_LINE}\n")
            sys.stderr.flush()
            raise InterruptedError(GONE)


def watched(
    gauges: checks_gate.Gauges, above: tuple[psutil.Process, ...] | None
) -> checks_gate.Gauges:
    """The gauges of the run, whose pause watches the processes above it, those of this
    process at its start when `above` is None."""
    kept = tuple(psutil.Process().parents()) if above is None else above
    pause = Watched(above=kept, sleep=gauges.sleep)
    return dataclasses.replace(gauges, sleep=pause)


def limit_of(environ: Mapping[str, str]) -> float | None:
    """The time limit of a run's command, `checks_group.LIMIT`; None, no limit, for a command
    under one of Lem's own checks (`procs.MARK`) or inside a run that holds a place."""
    if environ.get(procs.MARK):
        return None
    home = folders.home_for_writing(environ)
    if checks_place.inside(home, home / checks_gate.LOCK):
        return None
    return checks_group.LIMIT


def stopped(gate: checks_gate.Gate) -> int | None:
    """Wait at the gate; None when the run may start, else the exit of what stopped it."""
    with checks_group.trapped():
        try:
            gate.passed()
        except InterruptedError as stop:
            return checks_group.SIGNALLED + stop.args[0]
    return None


def ran(
    folder: Path,
    words: Sequence[str],
    environ: Mapping[str, str],
    gauges: checks_gate.Gauges | None = None,
    above: tuple[psutil.Process, ...] | None = None,
) -> int:
    """Wait in the line for the repository `folder` is in, then run the command and give its
    exit, `checks_group.LIMITED` past its limit (`limit_of`); the exit of a stop when the wait
    stopped."""
    command = words_of(words)
    if seat_profile.held(environ):
        code = checks_group.exited(command, keep_fds=True)
        return code if code >= 0 else checks_group.SIGNALLED - code
    gate = checks_gate.Gate(
        slug=slug_of(environ),
        repo=places.workspace(folder).checkout,
        teller=checks_tellers.Spoken(),
        test=True,
        gauges=watched(gauges or checks_gate.Gauges(), above),
    )
    with contextlib.ExitStack() as freeing:
        freeing.callback(gate.freed)
        stop = stopped(gate)
        if stop is not None:
            return stop
        os.environ.pop(checks_lender.MARK, None)
        code = checks_group.exited(command, keep_fds=True, limit=limit_of(os.environ))
    return code if code >= 0 else checks_group.SIGNALLED - code
