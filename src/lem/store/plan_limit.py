"""`plan-limit.json` in Lem's home folder: the record of the wait for the plan limit, one for the
Mac, so that the repositories on it share one wait.

The board server writes it whole at each look while a pane waits, under its own lock
`plan-limit.lock`, and is its one writer (`app/sessions/limit_step.py`); every open that Lem
starts by itself reads it, an open from the command line too. It holds the moment the server
wrote it, each waiting pane (its checkout, task, agterm session, the moment of its first 429 and
the model that 429 names, and its own newest try), the newest try of the wait and the next try.
A record that lists a pane holds, whatever its age: a wait never ends because the server did not
look. Its age only words the refusal of an open from the command line. No file, or one that lists
no pane, is no wait.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files, folders, locks
from lem.kernel.errors import Refusal
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from pathlib import Path

PLAN_LIMIT = "plan-limit.json"
LOCK = "plan-limit.lock"


class Waiting(Frozen, frozen=True, kw_only=True):
    """A pane that waits for the plan limit: the main checkout of its workspace, its task, its
    agterm session, the moment of the 429 it entered the wait with, the model that 429 names
    (None for a limit of the plan's session or week, which names none), and the moment of its
    own newest try (None before its first)."""

    checkout: str
    task: str
    session: str
    limit: Moment
    model: str | None = None
    tried: Moment | None = None


class Wait(Frozen, frozen=True, kw_only=True):
    """The wait for the plan limit: when the server wrote it, each waiting pane, the newest try
    of the wait and the next try; no pane is no wait."""

    at: Moment | None = None
    panes: tuple[Waiting, ...] = ()
    tried: Moment | None = None
    next: Moment | None = None

    def holds(self) -> bool:
        """Whether the wait holds every open that Lem starts by itself: it lists a pane."""
        return bool(self.panes)

    def since(self) -> Moment | None:
        """The oldest 429 of the wait, None when no pane waits."""
        return min((pane.limit for pane in self.panes), default=None)


def read(home: Path) -> Wait:
    """The record of the wait in Lem's home folder `home`; no wait when there is no file.
    Refused when the file is no record of the wait, since an open must not pass a wait it
    cannot read."""
    path = home / PLAN_LIMIT
    try:
        body = path.read_bytes()
    except FileNotFoundError:
        return Wait()
    try:
        return msgspec.json.decode(body, type=Wait)
    except msgspec.DecodeError as error:
        raise Refusal(
            "plan-limit",
            f"{path} is no record of the wait for the plan limit: {error}",
            f"the owner removes {path}; the board's server writes it again at its next look",
        ) from error


def write(home: Path, wait: Wait) -> None:
    """Write the record of the wait whole, under its lock in Lem's home folder `home`."""
    with locks.held(folders.home_marked(home) / LOCK):
        files.write_whole(home / PLAN_LIMIT, msgspec.json.encode(wait))
