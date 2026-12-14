"""The `Git` port's facts of paths (the design's part 4): the paths a range changed, those it
deleted or moved, the lines it changed in one of them and its whole diff, the commits of a
branch that a base holds already by their patch, what a merge commit changed beside git's own
merge of its parents, the commits of a tip after an earlier one, and the message of each commit
of a range; and the tip of every local branch in one call.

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
    """The message of each commit of a range, oldest first, the subject and the body as
    written (`git log --reverse --format=%B SINCE..UNTIL`): the review's inputs and the pull
    request read each repair's list of places in them
    (`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, rule C)."""

    def bodies(self, where: Path, since: str, until: str) -> tuple[Message, ...]: ...


class GitChanges(GitPatches, GitMessages, Protocol):
    """The paths that differ between two commits with no rename folded (`git diff --name-only
    --no-renames -z`), the paths of the older commit that the newer one deleted or moved, in
    their order, each move with where it went (`git diff --name-status -M --diff-filter=DR
    -z`), the lines of the older commit that each hunk of one path's diff with no context
    changes (`git diff -U0`), the whole diff of a range as a person reads it (`git diff
    --no-color --no-ext-diff --no-textconv`, `patch`); the diff of a merge commit against
    git's own merge of its parents (`git show --remerge-diff`), empty for a merge git made
    alone, whose form "is subject to change" (git-show, 2026-11-27); the commit a merge in
    progress takes in (`MERGE_HEAD`), None while no merge is in progress; and the tip of every
    branch under `refs/heads`, by its name after that prefix (`git for-each-ref refs/heads`).
    The commits of a tip by their patch are `GitPatches`, and the message of each commit of a
    range `GitMessages`."""

    def changed_paths(self, where: Path, since: str, until: str) -> tuple[str, ...]: ...
    def gone(self, where: Path, since: str, until: str) -> tuple[Gone, ...]: ...
    def changed_lines(
        self, where: Path, since: str, until: str, path: str
    ) -> tuple[Lines, ...]: ...
    def patch(self, where: Path, since: str, until: str) -> str: ...
    def remerge(self, where: Path, commit: str) -> str: ...
    def merge_head(self, where: Path) -> Sha | None: ...
    def heads(self, where: Path) -> dict[str, Sha]: ...
