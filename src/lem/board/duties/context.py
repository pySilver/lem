"""What one duty works with at one tick: the workspace's name on the board, the workspace with
its ports bound for this tick, the moment, and what the server keeps of it between ticks, every
task's record among it, which each duty reads through `records` or `every` with each file's
stamp checked at its read, so that the duties of a tick parse each record once while its file
stays.

The ports are bound as a command's are (`app/binding.py`), with the server's environment: an
act of a duty calls the same `app` function as the command of its name, in this process.
"""

import sys
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app import binding
from lem.app.sessions.here import Here

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime
    from pathlib import Path

    from lem.board.duties.memory import Kept
    from lem.records.record import Record
    from lem.store.places import Workspace
    from lem.store.survey import Survey


@dataclass(frozen=True, kw_only=True, slots=True)
class Duty:
    """One workspace at one tick."""

    name: str
    here: Here
    now: datetime
    kept: Kept

    @property
    def checkout(self) -> Path:
        """The workspace's main checkout."""
        return self.here.where.checkout

    @property
    def state(self) -> Path:
        """The workspace's state folder."""
        return self.here.where.state

    def records(self) -> Survey:
        """Every task's record that reads and the slugs of those that do not, as
        `survey.records` reads them now: the stamp of each record's file is read again, and a
        record whose stamp moved since the server last parsed it is parsed again, whoever
        wrote it (a duty of this tick, a merge or a cleanup thread, a session)."""
        return self.kept.records.records(self.state)

    def every(self) -> tuple[Record, ...]:
        """Every task's record, read as `records` reads them, or the refusal of `tasks.every`
        while one does not read."""
        return self.kept.records.every(self.state)

    def say(self, line: str) -> None:
        """One line in the server's log, with the workspace's name."""
        said(self.name, line)

    def show(self, key: str, problem: str) -> None:
        """Show `problem` as the board's problem `key`, with its line in the server's log as
        `shown` says."""
        shown(self.kept, self.name, key, problem)


def said(name: str, line: str) -> None:
    """One line in the server's log, with the name of its workspace `name`."""
    sys.stderr.write(f"lem serve: {name}: {line}\n")


def shown(kept: Kept, name: str, key: str, problem: str) -> None:
    """Show `problem` as the problem `key` on the board of the workspace `name`, and write its
    line in the server's log only when the board did not show these words under `key` before.

    One line at each tick filled the log to its cap within one day (the server's log,
    2026-11-30). A new problem, other words, or the same problem after the board forgot it
    writes its line again."""
    if kept.problems.get(key) != problem:
        said(name, problem)
    kept.problems[key] = problem


def bound(space: Workspace, environ: Mapping[str, str], home: Path) -> Here:
    """The workspace `space` with its ports bound for the server's environment and Lem's home
    folder `home`."""
    ports = binding.bound_for(space.checkout, environ)
    return Here(where=space, ports=ports, caller=None, home=home)
