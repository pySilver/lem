"""The `Git` port's facts of paths: the paths a range changed, those it
deleted or moved, the lines it changed in one of them and its whole diff, the commits of a
branch that a base holds already by their patch, what a merge commit changed beside git's own
merge of its parents, the commits of a tip after an earlier one, the message of each commit of a
range, and each line of the older commit that a range removes, by file; and the tip of every
local branch in one call.

The names are filesystem paths, ready for another call that names a file.
"""

from typing import TYPE_CHECKING, Protocol

from lem.records.base import Frozen, Sha

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git_facts import Commit, Lines


class Gone(Frozen, frozen=True, kw_only=True):
    """A path of the older commit that the newer one no longer holds there: deleted, or moved
    to `to`, as `git diff -M` pairs a move."""

    path: str
    to: str | None = None


class Message(Frozen, frozen=True, kw_only=True):
    """A commit of a range and its whole message, the subject and the body as written."""

    sha: Sha
    body: str


class Removed(Frozen, frozen=True, kw_only=True):
    """A path of the older commit whose lines a range removes, and each of those lines as
    written, with its indent and with no line end: a deleted file whole; no lines for a file
    whose diff git gives as binary, which a reader reads in the diff."""

    path: str
    lines: tuple[str, ...] = ()


class GitPatches(Protocol):
    """The commits of `tip` that `onto` lacks but whose patch it holds (`git log
    --cherry-mark`), which a rebase onto it leaves out; and the commits of `tip` that `earlier`
    lacks, oldest first, but for a commit whose patch is one of `earlier`'s, a merge, and each
    commit `base` holds (`git log --cherry-pick --right-only --no-merges EARLIER...TIP ^BASE`):
    what came after a red run, with the task's own commits rebased since left out."""

    def left_out(self, where: Path, onto: str, tip: str) -> tuple[Commit, ...]: ...
    def commits_after(
        self, where: Path, earlier: str, tip: str, base: str
    ) -> tuple[Commit, ...]: ...


class GitMessages(Protocol):
    """The message of each commit of a range, oldest first, the subject and the body as written
    (`git log --reverse --format=%B SINCE..UNTIL`): the review's inputs and the pull request
    read each repair's list of places in them.
    """

    def doc_modes(self, where: Path, rev: str) -> dict[str, str]: ...
    def bodies(self, where: Path, since: str, until: str) -> tuple[Message, ...]: ...


class GitRemoved(Protocol):
    """Each path of the older commit whose lines a range removes, in git's order of paths, with
    each line it removes (`git diff -U0 --no-renames`), a deleted file whole, a file whose diff
    git gives as binary by its path with no lines; no entry for an added file or one that only
    gains lines: the first review round reads in them each test the change removes.
    """

    def removed(self, where: Path, since: str, until: str) -> tuple[Removed, ...]: ...


class GitRanges(GitMessages, GitRemoved, Protocol):
    """What the commits of a range say (`GitMessages`) and what the range removes
    (`GitRemoved`)."""


class GitChanges(GitPatches, GitRanges, Protocol):
    """Changed paths with renames apart, moves with their destinations and hunks in the older
    file's lines. `patch` gives the plain diff. `git show --remerge-diff` shows what git's own
    merge did not do. Its form may change (git-show, 2026-11-27). `MERGE_HEAD` names the commit
    a merge takes in, None outside a merge.
    """

    def changed_paths(self, where: Path, since: str, until: str) -> tuple[str, ...]: ...
    def gone(self, where: Path, since: str, until: str) -> tuple[Gone, ...]: ...
    def changed_lines(
        self, where: Path, since: str, until: str, path: str
    ) -> tuple[Lines, ...]: ...
    def patch(self, where: Path, since: str, until: str) -> str: ...
    def remerge(self, where: Path, commit: str) -> str: ...
    def merge_head(self, where: Path) -> Sha | None: ...
    def heads(self, where: Path) -> dict[str, Sha]: ...
