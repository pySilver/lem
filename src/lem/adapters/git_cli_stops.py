"""A rebase or a merge that stopped, as the `git` adapter reads it: whether one is in progress in
a worktree, and the files it waits on. Lem's own rebase stops on the files git leaves unmerged;
a builder's rebase in progress, read by `rebase_state`, also on the files its stopped commit
staged."""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters.git_cli_names import listed
from lem.adapters.git_cli_shell import GIT, all_words
from lem.ports.faults import Unanswered
from lem.ports.git_facts import Conflict, GitRefused

if TYPE_CHECKING:
    import subprocess

    from lem.adapters.git_cli_shell import Shell

# The folders of a worktree's own git folder that hold a rebase in progress.
REBASE_FOLDERS = ("rebase-merge", "rebase-apply")
ABSOLUTE = "--path-format=absolute"
UNMERGED = "--diff-filter=U"
# Lem's rebase and its go-on with git's recorded resolutions off: a resolution git recalls and
# stages by itself (`rerere.autoupdate`) would hide a file of the conflict, and the stop would
# name only the files left unmerged.
UNRECORDED = ("-c", "rerere.enabled=false")


def rebase_folder(shell: Shell, where: Path) -> Path | None:
    """The folder of the rebase in progress in the worktree `where`, or None."""
    for name in REBASE_FOLDERS:
        found = git_file(shell, where, name)
        if found.is_dir():
            return found
    return None


def conflicted(shell: Shell, where: Path) -> tuple[str, ...]:
    """The files a stopped rebase left in conflict in `where`, shown (`git_cli_names`); with
    none unmerged, the files the stopped commit staged: git's recorded resolution of a
    conflict, which it stages by itself with `rerere.autoupdate`, still waits for a
    builder."""
    for which in (UNMERGED, "--cached"):
        found = named_by(shell, where, which)
        if found:
            return found
    return ()


def stop_of(
    shell: Shell, where: Path, ran: subprocess.CompletedProcess[str]
) -> Conflict | GitRefused:
    """What Lem's rebase or its go-on stopped on: each file it left unmerged, else git's words
    for a stop with none (a hook, a lock), which no builder resolves."""
    stopped = named_by(shell, where, UNMERGED) if rebase_folder(shell, where) else ()
    if stopped:
        return Conflict(files=stopped)
    return GitRefused(said=all_words(ran.stderr or ran.stdout))


def named_by(shell: Shell, where: Path, which: str) -> tuple[str, ...]:
    """The files `git diff WHICH` names in `where`, shown and sorted."""
    ran = shell.raw(where, "diff", which, "-z", "--name-only")
    if ran.returncode:
        said = ran.stderr.decode(errors="replace").strip()
        raise Unanswered(GIT, said or f"git diff exited {ran.returncode}")
    return tuple(sorted(listed(ran.stdout)))


def merge_stopped(shell: Shell, where: Path) -> tuple[str, ...] | None:
    """The files a merge that stopped in `where` left for a builder: those unmerged, else,
    when the merge stopped on a conflict whose resolution `rerere.autoupdate` staged (git
    keeps the conflict's `MERGE_RR` then), the files the merge staged; an empty tuple for a
    merge that stopped on none (a hook that refused its commit), None for no merge in
    progress."""
    if shell.commit_at(where, "MERGE_HEAD") is None:
        return None
    found = named_by(shell, where, UNMERGED)
    if found or not git_file(shell, where, "MERGE_RR").is_file():
        return found
    return named_by(shell, where, "--cached")


def git_file(shell: Shell, where: Path, name: str) -> Path:
    """The path of `name` in the git folder of the worktree `where`."""
    return Path(shell.said(where, "rev-parse", ABSOLUTE, "--git-path", name))


def too_old(shell: Shell, where: Path, said: bytes) -> str:
    """Why `git merge-tree --write-tree` gave no tree: git's words, and its version, since a
    git older than 2.38 has no `--write-tree`."""
    words = said.decode(errors="replace").strip() or "no tree"
    version = shell.tried(where, "--version").stdout.strip()
    return (
        f"git merge-tree failed ({words}); `git merge-tree --write-tree` needs git 2.38 "
        f"or newer, and `git --version` says {version}: the owner updates git, and the "
        "step runs again"
    )
