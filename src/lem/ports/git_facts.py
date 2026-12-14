"""What the `Git` port gives back besides a sha: a conflict, a refusal, a commit, a diff's
size, a rebase in progress, the lines a hunk changes, and what a worktree holds that no commit
does."""

import msgspec

from lem.records.base import Frozen, Sha

# The first words of a push that its lease refused: origin's branch is not at the commit named.
LEASE = "stale info"


class Conflict(Frozen, frozen=True, kw_only=True):
    """A merge or a rebase stopped on these files."""

    files: tuple[str, ...]


class GitRefused(Frozen, frozen=True, kw_only=True):
    """Git refused an act (a hook, a lock, a lease, a branch not at the commit named): its
    words, which begin with LEASE for a push its lease refused, and `lease`, true only for that
    push. A reader tells the lease by `lease`, never by the words: a refusal that is not the
    lease's may begin with the words of a hook, and a hook may print anything."""

    said: str
    lease: bool = False


class Commit(Frozen, frozen=True, kw_only=True):
    """A commit: its sha, its parents, its subject, its author's name, the id of its patch,
    and when it was committed, in seconds since the epoch (None when not read)."""

    sha: Sha
    parents: tuple[Sha, ...]
    subject: str
    author: str | None = None
    patch_id: str | None = None
    committed: int | None = None


class DiffStat(Frozen, frozen=True, kw_only=True):
    """What changed between two commits: the paths, and the lines added and removed."""

    paths: tuple[str, ...]
    added: int
    removed: int


class RebaseState(Frozen, frozen=True, kw_only=True):
    """A rebase in progress in a worktree: onto what, and the files it stopped on."""

    onto: Sha
    files: tuple[str, ...] = ()


class Lines(Frozen, frozen=True, kw_only=True):
    """The lines of a file at the older commit that one hunk of a diff with no context changes,
    `first` to `last`; a hunk that only adds lines has both at the line it adds them after (0
    at the top). `function` is the line git names in the hunk's header (`@@ ... @@ NAME`): by
    default the last line before the hunk that begins with a letter, `_` or `$`, or the one a
    diff driver of the repository's attributes finds; None when git names none. The numbers
    are those of the older commit; the name tells the place in a newer version of the file
    too, where lines added above it moved the numbers."""

    first: int
    last: int
    function: str | None = None


class Pending(Frozen, frozen=True, kw_only=True):
    """What a worktree holds that its commit does not: the paths whose file differs from the
    index (an unmerged path among them), each path whose index entry differs from HEAD's with
    an id that changes when the entry does, and the untracked paths git does not ignore. Each
    path is a filesystem path, ready for another call that names a file."""

    unstaged: tuple[str, ...] = ()
    staged: dict[str, str] = msgspec.field(default_factory=dict)
    untracked: tuple[str, ...] = ()

    def paths(self) -> tuple[str, ...]:
        """Each path with a change that no commit holds, or untracked, once, in sorted
        order: what a removal of the worktree would lose (a start again names them in its
        refusal); empty for a worktree that holds only its commit."""
        found = {*self.unstaged, *self.staged, *self.untracked}
        return tuple(sorted(found))
