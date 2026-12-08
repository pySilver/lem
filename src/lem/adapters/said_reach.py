"""Where and when a reader of the owner's words reaches (`ports/said.py`): whether a folder or a
file that another program names (a session's `cwd`, a note's document) is in one repository,
and whether a moment it names is in the window.

A path is in the repository when `store.places.checkout_of` of it is the repository's main
checkout: a task's worktree is in, and a separate clone nested under the checkout is out, since
the nearest `.git` names its own repository. A path outside every repository, or one whose `.git`
does not read, is out, never refused. A folder that is gone (a removed worktree) is judged by
the folders above it that are still there.
"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.store.places import checkout_of

if TYPE_CHECKING:
    from lem.records.base import Moment


@dataclass(kw_only=True, slots=True)
class Within:
    """The main checkout `checkout`, and what each path asked so far gave, since one session
    names the same folder in every record."""

    checkout: Path
    seen: dict[str, bool] = field(default_factory=dict)

    def holds(self, path: str | None) -> bool:
        """Whether `path` is in the repository."""
        if not path:
            return False
        if path not in self.seen:
            self.seen[path] = self.judged(Path(path))
        return self.seen[path]

    def judged(self, path: Path) -> bool:
        """Whether `path`, asked for the first time, is in the repository."""
        try:
            return checkout_of(path) == self.checkout
        except Refusal, OSError, ValueError:
            return False

    def named(self, path: str) -> str:
        """`path` as the owner reads it: relative to the checkout when it is under it, else
        whole."""
        try:
            return str(Path(path).resolve().relative_to(self.checkout))
        except ValueError:
            return path


@dataclass(frozen=True, kw_only=True, slots=True)
class Window:
    """The moments a reader keeps: at `since` or after it, every moment with None."""

    since: Moment | None

    def kept(self, stamp: str | None) -> datetime | None:
        """The moment of a record's `timestamp`, or None for one that does not read or that
        comes before the window."""
        try:
            moment = datetime.fromisoformat(stamp) if stamp else None
        except ValueError:
            return None
        if moment is None or moment.tzinfo is None:
            return None
        if self.since is not None and moment < self.since:
            return None
        return moment
