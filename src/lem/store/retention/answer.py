"""What one run of retention tells: each old ended task deleted whole, each one a live step still
needs, the lines of the two logs that went with the deleted ones, the old folders, the totals, the
cut of each young ended task to its permitted files, and what was skipped and failed.

`tasks`, `summarized` and `entries` are the keys of the fold of an old task to its small record,
which a release before made: they stay in the answer, and this release leaves them empty."""

import msgspec

from lem.records.base import Frozen, Moment
from lem.store.retention.files import Failed, Skipped
from lem.store.retention.folders import Folder


class Kept(Frozen, frozen=True, kw_only=True):
    """A young ended task cut to its permitted files: its status, the files that went (or would
    go) and their bytes."""

    task: str
    status: str
    files: tuple[str, ...]
    bytes: int


class Deleted(Frozen, frozen=True, kw_only=True):
    """An old ended task deleted whole (or that would be): its status, and the files of its
    folder and their bytes. A folder that a stopped run left in `gone/` has no status read."""

    task: str
    status: str | None = None
    files: int
    bytes: int


class Needed(Frozen, frozen=True, kw_only=True):
    """An old ended task that stays whole, and the live step that needs it."""

    task: str
    why: str


class Folded(Frozen, frozen=True, kw_only=True):
    """A task whose journal became (or would become) its summary, and how many entries it
    folded."""

    task: str
    status: str
    entries: int


class Cut(Frozen, frozen=True, kw_only=True):
    """The cut of the young ended tasks to the files a later step reads (`app/retention/`):
    each task with the files that went (or would go) and their bytes, and the totals. The run's
    `files` and `bytes` beside it count the old tasks and the old folders alone."""

    tasks: tuple[Kept, ...] = ()
    files: int = 0
    bytes: int = 0


class Pruned(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What one run did, or in a dry run would do: the days and where the number came from,
    the cutoff, each old task deleted whole and each one a live step needs, the lines of the two
    logs that went, the old folders, the totals, how many tasks were open, young and old, the cut
    of the young ended tasks, and what was skipped and failed."""

    dry_run: bool
    keep_days: int
    source: str = msgspec.field(name="from")
    before: Moment
    state: str
    tasks: tuple[Kept, ...] = ()
    summarized: tuple[Folded, ...] = ()
    entries: int = 0
    folders: tuple[Folder, ...] = ()
    files: int = 0
    bytes: int = 0
    open: int = 0
    young: int = 0
    old: int = 0
    deleted: tuple[Deleted, ...] = ()
    needed: tuple[Needed, ...] = ()
    lines: int = 0
    cut: Cut = msgspec.field(default_factory=Cut)
    skipped: tuple[Skipped, ...] = ()
    failed: tuple[Failed, ...] = ()
