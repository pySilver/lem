"""The `Git` port's facts of the refs (the design's part 4), a part of `GitPlaces`: what the
reader of the team's file asks git (`settings/base.py`) to tell which branch is the base and
which copy of it is the newer.

Each is read through git, never from the files under `.git`, so that a repository whose refs git
keeps in a reftable answers as one that keeps them as files. A ref or a path is absent only by
git's own answer that it is not there; any other failure raises `Unanswered`, so that a ref or a
file git cannot read is never taken for one that is not there.
"""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Sha


class GitRefs(Protocol):
    """Origin's default branch as the clone records it (`git symbolic-ref --quiet
    refs/remotes/origin/HEAD`), None when it records none; the commit a full ref names, None
    only when `git rev-parse --verify --quiet` exits 1; every branch, local (`main`) or
    origin's copy (`origin/main`), whose tip holds `path` (one `git for-each-ref` and one `git
    cat-file --batch-check`); and whether the checkout's file at `path`, as git would commit it
    (`git hash-object --path`, its checkout conversion undone), is the text `body`."""

    def origin_default(self, where: Path) -> str | None: ...
    def ref_of(self, where: Path, ref: str) -> Sha | None: ...
    def holding(self, where: Path, path: str) -> tuple[str, ...]: ...
    def unchanged(self, where: Path, path: str, body: bytes) -> bool: ...
