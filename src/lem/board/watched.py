"""The files whose stamps a board's stream reads, the settings' inputs among them."""

import contextlib
import hashlib
import re
from typing import TYPE_CHECKING

import msgspec

from lem.settings import places
from lem.store import busy

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
RECORDS = "tasks/*/task.json"
DIGITS = 16
SHARED = (
    "demo",
    "forge.json",
    "inbox.json",
    "backlog/*.md",
    "tasks/*/sessions.jsonl",
    "tasks/*/session-acts.jsonl",
)
# The list of workspaces, and the owner's word on the machine, which the sidebar's head shows.
HOME = ("workspaces.json", busy.BUSY)
# The files git keeps that name the branch the main checkout is on and origin's default branch,
# which say whose copy of the team's settings counts (`settings/base.py`).
GIT_HEADS = ("HEAD", "refs/remotes/origin/HEAD")

type Stamp = tuple[str, int, int, int]


class ViewStamp(msgspec.Struct, frozen=True):
    """The workspace version and the changes only an open stream compares."""

    version: str
    watched: str

    @property
    def rendered(self) -> str:
        """The token of the page as drawn, including the selected task's files."""
        return f"{self.version}.{self.watched}" if self.watched else self.version

    def with_live(self, revision: str) -> ViewStamp:
        """Account for the terminal and base tree alongside the file stamps."""
        if not revision:
            return self
        version = digest((), f"{self.version}:{revision}")
        return ViewStamp(version=version, watched=self.watched)


def stamped(path: Path) -> Stamp | None:
    """A file's name, inode, size and change time."""
    with contextlib.suppress(FileNotFoundError, NotADirectoryError):
        facts = path.lstat()
        return (str(path), facts.st_ino, facts.st_size, facts.st_mtime_ns)
    return None


def files(state: Path, home: Path) -> Iterable[Path]:
    """The files shared by the pages of this workspace."""
    yield from state.glob(RECORDS)
    for pattern in SHARED:
        yield from state.glob(pattern)
    for name in HOME:
        yield home / name
    yield from settings_files(state.parent.parent, home)
    yield from (state.parent.parent / "docs" / "backlog").glob("*.md")


def settings_files(checkout: Path, home: Path) -> Iterable[Path]:
    """The files the settings' load reads (`settings/base.py`, `settings/reading.py`): the
    branch the main checkout is on, origin's default branch, and the four settings files."""
    for name in GIT_HEADS:
        yield checkout / ".git" / name
    yield checkout / places.TEAM
    yield checkout / places.LOCAL
    yield places.path_of(places.Scope.home, home)
    yield places.path_of(places.Scope.machine, home)


def task_files(state: Path, slug: str | None) -> Iterable[Path]:
    """The additional files watched when a task is open."""
    if slug and SLUG.fullmatch(slug):
        task = state / "tasks" / slug
        if not task.is_symlink():
            yield from task.rglob("*")


def digest(paths: Iterable[Path], revision: str = "") -> str:
    """A version of the files and the results of the owner's acts."""
    found = sorted(filter(None, map(stamped, paths)))
    shown = repr((found, revision))
    return hashlib.sha256(shown.encode()).hexdigest()[:DIGITS]


def look(
    state: Path, home: Path, task: str | None = None, revision: str = ""
) -> ViewStamp:
    """The workspace event ID and the stamp of its open task."""
    return ViewStamp(
        version=digest(files(state, home), revision),
        watched=digest(task_files(state, task)) if task else "",
    )
