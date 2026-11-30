"""A stopped rebase that Lem goes on with, through real git (`GitResolve`): what the worktree
holds that its commit does not, the stage of the paths named, and the go-on.

The go-on opens no editor: the message of the commit the rebase replays stands, whatever editor
the developer's environment names. It runs with git's recorded resolutions off, as Lem's rebase
does (`git_cli_stops.UNRECORDED`). Paths keep the names git wrote (`-z`), so they can name a
file again.
"""

import os
from typing import TYPE_CHECKING

from lem.adapters.git_cli_shell import Shell
from lem.adapters.git_cli_stops import UNRECORDED, rebase_folder, stop_of
from lem.ports.git_facts import Conflict, GitRefused, Pending

if TYPE_CHECKING:
    from pathlib import Path

# The editor of the go-on's commit, which git reads before any setting: one that keeps the
# message as it is.
EDITOR = "GIT_EDITOR"
KEEPS = "true"


class Resolve(Shell):
    """What a stopped rebase's worktree holds that its commit does not, the stage of named
    paths, and the go-on."""

    def pending(self, where: Path) -> Pending:
        changed = ("diff", "--name-only", "--no-renames", "-z")
        indexed = ("diff", "--cached", "--raw", "--no-abbrev", "--no-renames", "-z")
        others = ("ls-files", "--others", "--exclude-standard", "-z")
        return Pending(
            unstaged=paths_of(self.output(where, *changed)),
            staged=entries_of(self.output(where, *indexed)),
            untracked=paths_of(self.output(where, *others)),
        )

    def stage(self, worktree: Path, paths: tuple[str, ...]) -> None:
        if paths:
            self.said(worktree, "add", "--all", "--", *paths)

    def go_on(self, worktree: Path) -> str | Conflict | GitRefused:
        editorless = Shell(environ={**self.environ, EDITOR: KEEPS})
        ran = editorless.tried(worktree, *UNRECORDED, "rebase", "--continue")
        if not ran.returncode and rebase_folder(self, worktree) is None:
            return self.head(worktree)
        return stop_of(self, worktree, ran)


def paths_of(output: bytes) -> tuple[str, ...]:
    """The paths of a `-z` list, each once, as filesystem paths."""
    found = (os.fsdecode(path) for path in output.split(b"\0") if path)
    return tuple(dict.fromkeys(found))


def entries_of(output: bytes) -> dict[str, str]:
    """Each path of a `git diff --raw -z --no-renames` list with its entry: the modes, the
    objects and the status, which change when the index entry does."""
    fields = iter(output.split(b"\0"))
    found: dict[str, str] = {}
    for entry in fields:
        path = next(fields, b"")
        if path:
            found[os.fsdecode(path)] = entry.decode()
    return found
