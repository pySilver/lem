"""What the views of a workspace read: each task's record and what lies beside it, the tasks'
sessions as the terminal showed them, the lines of an open that wait for the owner with no task,
the backlog, the Inbox's record, the look at the forge, a newer release of Lem as the board server
holds it, and who asks for the page at what minute.

A view is a pure function of this value: `gather.py` reads it from a workspace once for a page,
and a test builds it from the records it holds.
"""

from dataclasses import dataclass, field
from functools import cached_property
from typing import TYPE_CHECKING

from lem.app.owner import merge_look
from lem.app.sessions.acts import Act
from lem.board.views import facts, owed
from lem.model.owner.looks import Look, MergeBasis, Session, Stop
from lem.records import base, record
from lem.records.landing.explainer import Page

if TYPE_CHECKING:
    from datetime import datetime, tzinfo

    from lem.app.owner.line_looks import LineWaits
    from lem.board.inputs.layout import Viewer
    from lem.board.views import backlog_read, inbox_read
    from lem.model.owner.looks import Rows
    from lem.model.update.news import Installs, News


class Seen(base.Frozen, frozen=True, kw_only=True):
    """The task record with its session, guard, branch and worktree facts. Only the open task needs
    its files and plan (`previews.py`). Keep explainer titles and readable merge page records by
    path. None for branch items means git could not tell.
    """

    record: record.Record
    acts: tuple[Act, ...] = ()
    files: tuple[str, ...] = ()
    prose: tuple[tuple[str, str], ...] = ()
    plan_file: facts.PlanFile | None = None
    titles: tuple[tuple[str, str], ...] = ()
    stats: tuple[facts.Stat, ...] = ()
    head: facts.Commit | None = None
    filed: tuple[facts.Filed, ...] | None = None
    worktree: bool = False
    session: Session | None = None
    stop: Stop | None = None
    made: tuple[tuple[str, Page], ...] = ()

    basis: MergeBasis = MergeBasis()

    def merge_look(self) -> Look:
        """The record and the base its merge review must cover."""
        return merge_look.look(self.record, self.basis)

    def text(self, name: str) -> str | None:
        """The prose of the file `name` of the task's folder, or None when it is not there."""
        return next((body for path, body in self.prose if path == name), None)


@dataclass(frozen=True, kw_only=True, slots=True)
class Clock:
    """The minute of the page and the zone its clock reads in."""

    now: datetime
    zone: tzinfo


@dataclass(frozen=True, kw_only=True, slots=True)
class Place:
    """The workspace: its repository's name, the base branch its tasks land on, the path of
    its main checkout, and its backlog folder."""

    repo: str
    base: str
    path: str
    backlog: str = "docs/backlog"


@dataclass(frozen=True, kw_only=True, slots=True)
class Forge:
    """The board server's last look at the forge: when, why its file did not read, the tasks
    whose pull request it called conflicting at the head Lem proposed last, when the last look
    that saw each task's pull request ran, by the task's slug, and the time and the forge's
    words of the last look that failed."""

    looked: datetime | None = None
    problem: str | None = None
    conflicts: frozenset[str] = frozenset()
    looks: dict[str, datetime] = field(default_factory=dict)
    failed: datetime | None = None
    failure: str | None = None


@dataclass(frozen=True, kw_only=True, slots=True)
class Ready:
    """A newer release of Lem for this Mac (`board/release_look.py`), and the installs the
    board server read it from."""

    news: News
    installs: Installs


@dataclass(frozen=True, kw_only=True)
class World:
    """One workspace at the page's minute, with tasks, reads, problems and release notice. Keep
    lines of an open apart from task waits. A frame alone adds details only for the open task
    and skips the backlog. Leave room to cache `waiting` once per world so a replacement reads
    it anew.
    """

    viewer: Viewer
    clock: Clock
    version: str
    place: Place
    tasks: tuple[Seen, ...]
    unknown: str | None = None
    backlog: backlog_read.Shelved | None = None
    inbox: inbox_read.Inbox | None = None
    forge: Forge = field(default_factory=Forge)
    problems: tuple[str, ...] = ()
    unread: tuple[str, ...] = ()
    queue_failures: dict[str, str] = field(default_factory=dict)
    running: frozenset[str] = frozenset()
    demo: bool = False
    whole: bool = True
    lines: tuple[LineWaits, ...] = ()
    release: Ready | None = None

    @cached_property
    def waiting(self) -> Rows:
        """What waits for the owner, read once for the world (`owed.counted`)."""
        return owed.counted(self)
