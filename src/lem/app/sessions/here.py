"""What every command of a task's session starts from: the workspace of the folder it runs in,
its ports bound to their adapters, the terminal's session it runs in, Lem's home folder, and the
envelope it prints."""

import os
import threading
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING

import msgspec

from lem.app import wiring
from lem.app.sessions.phase import Phase, phase_of, phase_or_none
from lem.kernel import paths
from lem.kernel.envelope import Envelope, Next
from lem.ports.place import Place
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.task import Task

# Where a task's worktree is, under the main checkout.
WORKTREES = ".lem/worktrees"


@dataclass(frozen=True, kw_only=True, slots=True)
class Here:
    """A workspace, its ports, the terminal's session the command runs in, and Lem's home."""

    where: places.Workspace
    ports: wiring.Ports
    caller: str | None = None
    home: Path | None = None

    def folder(self, slug: str) -> Path:
        """The folder of the task `slug`; refused for a name that is no task's."""
        return places.task_folder(self.where.state, slug)

    def worktree(self, slug: str) -> Path | None:
        """The task's worktree, when it is there."""
        path, entry = PLACES.of(self.where.checkout, slug)
        return path if entry.exists() else None

    def phase(self, task: Task) -> Phase:
        """The phase of the task's session now; refused for a task that gets none."""
        return phase_of(task, worktree=self.worktree(task.slug) is not None)

    def phase_or_none(self, task: Task) -> Phase | None:
        """The phase of the task's session now; None for a task that gets none."""
        return phase_or_none(task, worktree=self.worktree(task.slug) is not None)


@dataclass(frozen=True, slots=True)
class Places:
    """Each task's worktree and its `.git` entry, by the main checkout and the task's name,
    made at their first need and kept: a list of every task's session asks for each task's
    worktree at each run of the board server's watch. Whether the worktree is there is asked
    of the disk at each call."""

    made: dict[tuple[Path, str], tuple[Path, Path]] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def of(self, checkout: Path, slug: str) -> tuple[Path, Path]:
        """The worktree of the task `slug` under `checkout`, and its `.git` entry."""
        key = (checkout, slug)
        with self.lock:
            found = self.made.get(key)
        if found is None:
            path = checkout / WORKTREES / slug
            found = (path, path / ".git")
            with self.lock:
                self.made[key] = found
        return found


PLACES = Places()


def local(folder: Path) -> Here:
    """Bind the ports without asking the terminal host for a caller."""
    where = places.workspace(folder)
    home = paths.home(os.environ)
    place = Place(checkout=where.checkout, home=home, environ=os.environ)
    return Here(where=where, ports=wiring.bound(place), home=home)


def bound(folder: Path) -> Here:
    """Bind the caller for operations on a terminal session."""
    context = local(folder)
    return replace(context, caller=context.ports.terminal.here())


def enveloped(outcome: msgspec.Struct, say: str, then: str | None = None) -> Envelope:
    """The envelope of a command of a session: its outcome, the line for the owner, and the
    command the caller runs next in the background, when there is one."""
    encoded = msgspec.Raw(msgspec.json.encode(outcome))
    following = None if then is None else Next(act="run", command=then)
    return Envelope(ok=True, outcome=encoded, say=say, following=following)
