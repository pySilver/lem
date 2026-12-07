"""The transcripts of a repository's Claude Code sessions.

Claude Code keeps a session's transcript as `projects/NAME/ID.jsonl` under `CLAUDE_CONFIG_DIR`,
else `~/.claude`, with NAME the folder the session started in, each character but a letter or a
digit written as `-`: `/Users/me/lem/.lem/worktrees/fix` is `-Users-me-lem--lem-worktrees-fix`
(read in the owner's folder of Claude Code 2.1.337, 2026-12-07). No file maps a repository to
these folders, so the folders of a checkout are the one named for it and each whose name starts
with that name and a `-`: its worktrees under `.lem/worktrees/`, its subfolders, and a sibling
folder whose name starts the same, which the check of each record's `cwd` leaves out. A session
that started outside the checkout is not read. A subagent's transcript, in a folder below a
session's, holds no words of the owner and is not read either.
"""

import re
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.records.base import Moment

# Each character Claude Code writes as `-` in a project folder's name.
UNNAMED = re.compile(r"[^A-Za-z0-9]")


def home_of(environ: Mapping[str, str]) -> Path:
    """The folder of Claude Code's own files: `CLAUDE_CONFIG_DIR`, else `~/.claude`."""
    named = environ.get("CLAUDE_CONFIG_DIR")
    if named:
        return Path(named)
    return Path(environ.get("HOME", "~")).expanduser() / ".claude"


def transcripts(home: Path, checkout: Path, since: Moment | None) -> tuple[Path, ...]:
    """The transcripts of the sessions of `checkout` under `home`, each changed at `since` or
    after it, oldest first; none when Claude Code keeps no project folder there. A folder Lem
    cannot list raises `OSError`."""
    found = [
        path for folder in folders(home, checkout) for path in folder.glob("*.jsonl")
    ]
    floor = since.timestamp() if since else float("-inf")
    changed = sorted((path.stat().st_mtime, path) for path in found)
    return tuple(path for when, path in changed if when >= floor)


def folders(home: Path, checkout: Path) -> list[Path]:
    """The project folders under `home` named for `checkout` or for a folder under it."""
    projects = home / "projects"
    if not projects.is_dir():
        return []
    name = UNNAMED.sub("-", str(checkout))
    return [
        one
        for one in sorted(projects.iterdir())
        if one.name == name or one.name.startswith(f"{name}-")
    ]
