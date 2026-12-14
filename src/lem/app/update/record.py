"""The record of the update of Lem, `update.json` in Lem's home folder, and its lock, `update.lock`
(`docs/plans/2026-12-13-board-offers-the-new-release-with-its-changelog.md`, task 2; question 10).

One lock holds one update at a time, the board's and the terminal's alike. The run that takes it
names itself: it makes an attempt id, writes it into the lock file and into the record at once,
and prints `attempt: ID` as its first line on standard error. A start that finds the lock held
prints the id of the run that holds it the same way and starts nothing. Each end of a run, its
refusal before a step and its fault too, writes its attempt with its end, so that a reader never
takes an earlier run's result for this one's: the board's overlay shows the record only when its
`attempt` is the id of its own confirm.

The record holds the target release, each step with its command, its folder, its state (`waits`,
`runs`, `done`, `failed`, `not run`), its exit and the last lines of its output, the installs the
update leaves, the steps for the owner to take by hand, and its end with its refusal.
"""

import secrets
import time
from typing import TYPE_CHECKING, Literal

import msgspec

from lem.kernel import clock, files
from lem.kernel.envelope import Refused
from lem.model.update.steps import Hand, Left
from lem.records.base import Moment

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.model.update.steps import Step

type State = Literal["waits", "runs", "done", "failed", "not run"]

RECORD = "update.json"
LOCK = "update.lock"
FIRST = "attempt: "
# How long a start that finds the lock held waits for the holder's id in the lock file, in
# seconds: the holder writes it right after it takes the lock. A guess.
HOLDER_WAIT = 3.0
PAUSE = 0.1


class Ran(msgspec.Struct, frozen=True, kw_only=True, omit_defaults=True):
    """One step of a run: its command as the owner would type it, the install it takes in the
    owner's words, its folder, its state, its exit, the last lines of its output, and the words
    of a failure that is no exit (an install still behind after the step), with its fix."""

    command: str
    name: str
    folder: str | None = None
    state: State = "waits"
    exit: int | None = None
    said: tuple[str, ...] = ()
    why: str | None = None


class Run(msgspec.Struct, frozen=True, kw_only=True, omit_defaults=True):
    """The record of one run of the update: its attempt id and its start, its target release
    once it is known, whether it waits for the owner's yes in a terminal, its steps, the
    installs it leaves, the steps for the owner to take by hand, and its end with its refusal,
    None while it runs."""

    attempt: str
    started: Moment
    target: str | None = None
    asks: bool = False
    steps: tuple[Ran, ...] = ()
    left: tuple[Left, ...] = ()
    hand: tuple[Hand, ...] = ()
    ended: Moment | None = None
    refusal: Refused | None = None


def ran_of(step: Step) -> Ran:
    """The record of a step that waits."""
    return Ran(command=step.line, name=step.name, folder=step.folder)


def read(home: Path) -> Run | None:
    """The record in Lem's home folder `home`; None when there is none or it does not read."""
    try:
        return msgspec.json.decode((home / RECORD).read_bytes(), type=Run)
    except OSError, msgspec.DecodeError:
        return None


def written(home: Path, run: Run) -> Run:
    """Write the record `run` whole in Lem's home folder `home`, and give it back."""
    files.write_whole(home / RECORD, msgspec.json.encode(run))
    return run


def attempt_of(now: datetime) -> str:
    """A new attempt id: the moment and six hex digits, `20261213T232916Z-a1b2c3`."""
    return f"{clock.compact(now)}-{secrets.token_hex(3)}"


def first_line(attempt: str) -> str:
    """The first line a run prints on standard error: the attempt it is, or that holds the
    lock."""
    return f"{FIRST}{attempt}"


def named(line: str) -> str | None:
    """The attempt id of a first line; None for a line of another form."""
    if not line.startswith(FIRST):
        return None
    return line.removeprefix(FIRST).split(maxsplit=1)[0] or None


def holder(lock: Path, wait: float = HOLDER_WAIT) -> str | None:
    """The attempt id that the holder of the lock file `lock` wrote into it, waiting up to
    `wait` seconds for it; None when none comes."""
    deadline = time.monotonic() + wait
    while True:
        found = lock.read_text(encoding="utf-8").strip() if lock.is_file() else ""
        if found or time.monotonic() >= deadline:
            return found or None
        time.sleep(PAUSE)
