"""The `Git` port: the facts the landing reads and the acts it takes (the design's part 4).

Every path is a checkout or a worktree on disk; every commit is a full sha. A fact never
changes the repository. An act that git refuses (a conflict, a hook, a lease) gives its typed
refusal; one that could not run raises `Unanswered`. The port is nine parts of seven methods or
fewer, joined in `GitFacts`, `GitActs` and `Git`; the paths of a commit and a range and the
commits of a tip by their patch (`ports/git_changes.py`) are two parts of `GitHistory`, the
go-on of a stopped rebase (`ports/git_resolve.py`) a part of `GitRewrite`, the tag (`GitTags`) a
part of `GitBranches`, and the facts of the
refs that the reader of the team's file asks (`ports/git_refs.py`) a part of `GitPlaces`.
"""

from typing import TYPE_CHECKING, Protocol

from lem.ports.git_changes import GitChanges
from lem.ports.git_refs import GitRefs
from lem.ports.git_resolve import GitResolve

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.git_facts import Commit, Conflict, DiffStat, GitRefused, RebaseState
    from lem.ports.git_worktree import Registered
    from lem.records.base import Sha


class GitHistory(GitChanges, Protocol):
    """Facts of the commits: a ref's tip and a commit's tree, their ancestry, a range, its size,
    and the tree a merge would make; and the paths of a commit and a range (`GitChanges`)."""

    def tip(self, where: Path, ref: str) -> Sha | None: ...
    def tree(self, where: Path, rev: str) -> Sha: ...
    def merge_base(self, where: Path, first: str, second: str) -> Sha | None: ...
    def is_ancestor(self, where: Path, older: str, newer: str) -> bool: ...
    def commits(self, where: Path, since: str, until: str) -> tuple[Commit, ...]: ...
    def diff_stat(self, where: Path, since: str, until: str) -> DiffStat: ...
    def merge_tree(self, where: Path, base: str, tip: str) -> Sha | Conflict: ...


class GitPlaces(GitRefs, Protocol):
    """Facts of the checkouts: the branch one is on, its cleanness (with its untracked files,
    or of what git tracks only) and its rebase, a file at a commit, the remote's branch as last
    fetched, origin's address as the checkout's own configuration names it, and whether the
    checkout's index holds a path.

    `show` gives None only when the rev names nothing or its tree holds no such path; a commit,
    a tree or a file that git cannot read raises `Unanswered`, so that no other text stands in
    for a file that is there. `tracked` reads `path` as it is written, never as a pattern, so
    that a `*` or a `?` in a file's name matches no other file, and where git folds case
    (`core.ignorecase`) in any case of its letters, so that a path the disk opens as a tracked
    file reads as tracked; an index that git cannot read raises `Unanswered`."""

    def branch_of(self, where: Path) -> str | None: ...
    def clean(self, where: Path, *, untracked: bool = True) -> bool: ...
    def show(self, where: Path, rev: str, path: str) -> bytes | None: ...
    def rebase_state(self, where: Path) -> RebaseState | None: ...
    def remote_head(self, where: Path, branch: str) -> Sha | None: ...
    def origin_url(self, where: Path) -> str | None: ...
    def tracked(self, where: Path, path: str) -> bool: ...


class GitFacts(GitHistory, GitPlaces, Protocol):
    """Every fact, none of which changes the repository."""


class GitRewrite(GitResolve, Protocol):
    """The acts on a task's branch: fetch, rebase (with git's recorded resolutions off, its stop
    on each file git leaves unmerged) and its abort, a merge commit of `ref` into
    the worktree's branch (which stops on a conflict and leaves it to a builder, or is
    refused and leaves nothing), commit (which a hook may refuse), and the push of the commit
    named, never of whatever the branch holds then, with a lease on the commit Lem pushed last
    (`landing.md` H 3), None when the branch is new."""

    def fetch(self, where: Path) -> None: ...
    def rebase(
        self, worktree: Path, onto: str, *, reapply: bool
    ) -> Sha | Conflict | GitRefused: ...
    def abort(self, worktree: Path) -> None: ...
    def merge(
        self, worktree: Path, ref: str, message: str
    ) -> Sha | Conflict | GitRefused: ...
    def commit(
        self, worktree: Path, message: str, paths: tuple[str, ...]
    ) -> Sha | GitRefused: ...
    def push(
        self, worktree: Path, branch: str, expect: Sha | None, *, commit: Sha
    ) -> Sha | GitRefused: ...


class GitTags(Protocol):
    """The tag that keeps a commit reachable once its branch is deleted (a start again keeps
    the old branch's tip under `lem/again/SLUG`): `name` is the tag's name under `refs/tags/`,
    made at `commit` and pushed nowhere. A tag of that name at `commit` already is no act and
    no refusal, so that a run again after a cut passes it; one at another commit, or a
    `commit` that names none, is refused, and nothing moves."""

    def tag(self, checkout: Path, name: str, commit: Sha) -> GitRefused | None: ...


class GitBranches(GitTags, Protocol):
    """The acts on worktrees and branches: add and remove a worktree (with a `start`, on a new
    branch cut from it, refused when the branch is there; with None, on the branch as it is),
    add a branch with no worktree, move a worktree's branch back to a commit and delete a
    branch, each only at the commit named, and fast-forward a checkout; and the worktree git
    still registers for a task (at its path, or any, the main checkout too, that holds its
    branch), which the cleanup reads before it deletes anything; and a tag (`GitTags`)."""

    def worktree_add(
        self, checkout: Path, path: Path, branch: str, start: str | None
    ) -> GitRefused | None: ...
    def worktree_remove(self, checkout: Path, path: Path) -> None: ...
    def branch_add(
        self, checkout: Path, branch: str, start: str
    ) -> Sha | GitRefused: ...
    def reset(self, worktree: Path, commit: Sha, expect: Sha) -> Sha | GitRefused: ...
    def branch_delete(self, checkout: Path, branch: str, expect: Sha) -> bool: ...
    def fast_forward(self, checkout: Path, ref: str) -> Sha | GitRefused: ...
    def registered(
        self, checkout: Path, path: Path, branch: str
    ) -> Registered | None: ...


class GitActs(GitRewrite, GitBranches, Protocol):
    """Every act, and the fact of a stopped rebase that its go-on reads (`GitResolve`)."""


class Git(GitFacts, GitActs, Protocol):
    """The whole port."""
