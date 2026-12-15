"""The facts of the `Git` port through real git: the history (`GitHistory`) and the checkouts
(`GitPlaces`); the paths (`GitChanges`) are `git_cli_changes.py`. None of them changes the
repository."""

from itertools import chain
from os import fsdecode, fsencode
from os.path import normpath
from pathlib import PurePosixPath
from typing import TYPE_CHECKING
from unicodedata import normalize

from lem.adapters.git_cli_names import listed
from lem.adapters.git_cli_shell import GIT, QUIET, Shell, fault_words, last_words
from lem.adapters.git_cli_stops import conflicted, rebase_folder, too_old
from lem.ports.faults import Unanswered
from lem.ports.git_facts import Commit, Conflict, DiffStat, RebaseState

# The sha, parents, author, commit time and subject on one `git log` line, with NUL between
# fields.
LOG_FIELDS = "%H%x00%P%x00%an%x00%ct%x00%s"
if TYPE_CHECKING:
    import subprocess
    from collections.abc import Iterator
    from pathlib import Path

type StatRow = tuple[int, int, tuple[str, ...]]

# git's three-way merge with no write to a worktree, an index or a ref, the base as its first
# side as a rebase applies them, and the files of a conflict by the names git wrote.
MERGE_TREE = ("--write-tree", "--name-only", "-z", "--no-messages")


class History(Shell):
    """A ref's tip, a commit's tree, their ancestry, a range and its size, and the tree a
    merge would make."""

    def tip(self, where: Path, ref: str) -> str | None:
        return self.commit_at(where, ref)

    def tree(self, where: Path, rev: str) -> str:
        return self.said(where, "rev-parse", f"{rev}^{{tree}}")

    def merge_base(self, where: Path, first: str, second: str) -> str | None:
        ran = self.tried(where, "merge-base", first, second)
        if ran.returncode > 1:
            raise Unanswered(GIT, last_words(ran))
        return None if ran.returncode else ran.stdout.strip()

    def is_ancestor(self, where: Path, older: str, newer: str) -> bool:
        ran = self.tried(where, "merge-base", "--is-ancestor", older, newer)
        return not ran.returncode

    def commits(self, where: Path, since: str, until: str) -> tuple[Commit, ...]:
        found = self.output(
            where, "log", "--reverse", f"--format={LOG_FIELDS}", f"{since}..{until}"
        )
        lines = found.decode().split("\n")
        return tuple(commit_of(line) for line in lines if line)

    def diff_stat(self, where: Path, since: str, until: str) -> DiffStat:
        ran = self.raw(where, "diff", "--numstat", "-z", since, until, "--")
        if ran.returncode:
            said = ran.stderr.decode(errors="replace").strip()
            raise Unanswered(GIT, said or f"git exited {ran.returncode}")
        rows = tuple(numstat(ran.stdout))
        return DiffStat(
            paths=tuple(chain.from_iterable(row[2] for row in rows)),
            added=sum(row[0] for row in rows),
            removed=sum(row[1] for row in rows),
        )

    def merge_tree(self, where: Path, base: str, tip: str) -> str | Conflict:
        ran = self.raw(where, "merge-tree", *MERGE_TREE, base, tip)
        tree, _, named = ran.stdout.partition(b"\0")
        if ran.returncode > 1 or not tree:
            raise Unanswered(GIT, too_old(self, where, ran.stderr))
        if ran.returncode:
            return Conflict(files=tuple(sorted(listed(named))))
        return tree.decode()


class Places(Shell):
    """The branch a checkout is on, a worktree's cleanness and rebase, a file at a commit, the
    remote's branch as last fetched, origin's address, and whether the index holds a path."""

    def branch_of(self, where: Path) -> str | None:
        return self.said(where, "branch", "--show-current") or None

    def clean(self, where: Path, *, untracked: bool = True) -> bool:
        return clean(self, where, untracked=untracked)

    def show(self, where: Path, rev: str, path: str) -> bytes | None:
        # Absent only by these two answers: `rev-parse` exits 1 for a name that is not there,
        # and `ls-tree` exits 0 with no line for a path the tree does not hold. A lost commit,
        # tree or blob, or a repository git refuses, fails one of the three with another exit.
        named = self.tried(where, "rev-parse", "--verify", QUIET, rev)
        if named.returncode == 1:
            return None
        if named.returncode:
            raise Unanswered(GIT, last_words(named))
        listed = self.raw(where, "ls-tree", "--full-tree", rev, "--", path)
        if listed.returncode:
            raise Unanswered(GIT, said_by(listed))
        if not listed.stdout:
            return None
        read = self.raw(where, "cat-file", "blob", f"{rev}:{path}")
        if read.returncode:
            raise Unanswered(GIT, said_by(read))
        return read.stdout

    def rebase_state(self, where: Path) -> RebaseState | None:
        folder = rebase_folder(self, where)
        if folder is None:
            return None
        onto = (folder / "onto").read_text(encoding="utf-8").strip()
        return RebaseState(onto=onto, files=conflicted(self, where))

    def remote_head(self, where: Path, branch: str) -> str | None:
        return self.commit_at(where, f"refs/remotes/origin/{branch}")

    def origin_url(self, where: Path) -> str | None:
        # the checkout's own configuration only, as `lem init` reads it (notes/settings.md)
        named = ("config", "--local", "--get", "remote.origin.url")
        return self.tried(where, *named).stdout.strip() or None

    def tracked(self, where: Path, path: str) -> bool:
        # `:(literal)` reads the path as it is written: as a pattern, a `*` or a `?` in an
        # item's name would match another file. The list is compared whole, so that a folder
        # of that name, which matches each file in it, is no tracked file. Where git folds
        # case (`folds_case`), `docs/backlog/A.md` opens the file the index holds as
        # `docs/backlog/a.md`, so each entry of its folder is compared as that disk reads it.
        named = normpath(path)
        folds = folds_case(self, where)
        spec = (
            f":(literal,icase){PurePosixPath(named).parent}"
            if folds
            else f":(literal){named}"
        )
        found = self.output(where, "ls-files", "-z", "--", spec)
        return named_in(named, found, folds=folds)


def named_in(named: str, found: bytes, *, folds: bool) -> bool:
    """Whether the list of `ls-files -z`, `found`, holds the path `named`, each as a disk that
    folds case reads it when it `folds`."""
    entries = found.split(b"\0")
    if not folds:
        return fsencode(named) in entries
    return folded(named) in {folded(fsdecode(entry)) for entry in entries}


def folds_case(shell: Shell, where: Path) -> bool:
    """Whether git in `where` reads two paths that differ only in case as one file
    (`core.ignorecase`, which git sets at its init on a disk that folds case)."""
    named = ("config", "--bool", "--get", "core.ignorecase")
    return shell.tried(where, *named).stdout.strip() == "true"


def folded(path: str) -> str:
    """`path` as a disk that folds case reads it: its letters in one case, in Unicode's
    composed form, so that a name git keeps composed and one typed decomposed are one."""
    return normalize("NFC", path).casefold()


def commit_of(line: str) -> Commit:
    """One line of `LOG_FIELDS` as a commit."""
    sha, parents, author, rest = line.split("\0", 3)
    committed = rest.partition("\0")
    return Commit(
        sha=sha,
        parents=tuple(parents.split()),
        author=author,
        subject=committed[2],
        committed=int(committed[0]),
    )


def said_by(ran: subprocess.CompletedProcess[bytes]) -> str:
    """What a git that wrote bytes said of its fault, as `last_words` gives it."""
    return fault_words(ran.stderr.decode(errors="replace"), ran.returncode)


def counted(number: bytes) -> int:
    """A count of `--numstat`; a binary file's `-` counts no line."""
    return int(number) if number.isdigit() else 0


def clean(shell: Shell, where: Path, *, untracked: bool = True) -> bool:
    """Whether the worktree and index hold only what the commit holds."""
    files = "--untracked-files=normal" if untracked else "--untracked-files=no"
    return not shell.said(where, "status", "--porcelain", files)


def names(path: bytes, fields: Iterator[bytes]) -> tuple[str, ...]:
    """One path, or both paths Git puts after an empty path field for a rename."""
    if path:
        return (fsdecode(path),)
    return fsdecode(next(fields)), fsdecode(next(fields))


def numstat(packet: bytes) -> Iterator[StatRow]:
    """The line counts and literal paths in Git's NUL-delimited numstat."""
    fields = iter(packet.split(b"\0"))
    for chunk in fields:
        if chunk:
            added, removed, path = chunk.split(b"\t", 2)
            yield counted(added), counted(removed), names(path, fields)
