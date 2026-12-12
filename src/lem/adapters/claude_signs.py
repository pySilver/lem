"""The signs of work of one Claude Code transcript, for the `Harness` port on Claude Code
(`harness_claude`).

Its newest sign is the newest of its main thread and of each of its subagents
(`ID/subagents/agent-*.jsonl` beside it, each with an `agent-*.meta.json` that is no
transcript); its turn, the moment that turn ended, the plan limit that ended it and whether an
API error or an interrupt ended it are its main thread's alone, since an interview's scout runs in
the background while the session's turn has ended on its question to the owner. A shell command
of the session runs when a direct child of its Claude Code process sources the shell's
snapshot.

When no process file of the transcript's folder names the session, when its pid is gone, or
when the process table does not read, the transcript still gives its newest sign. With no
process to read there is no evidence that no shell runs, and a guard that restarted such a
session could put two agents on one task.

The subagents' folder is listed again only when its stamp moved (`Subagents`), and each of its
transcripts is stamped at each read (`claude_tail.Kept`). A folder that does not list is kept by
nothing, and listed again at the next read.
"""

import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import claude_processes, claude_tail
from lem.ports.harness import Signs
from lem.store.survey import FolderStamp, folder_stamp

if TYPE_CHECKING:
    from datetime import datetime

    from lem.ports.harness import Transcript

# The mark of a Bash tool's command line: it sources the shell's snapshot first. A subagent's
# Bash command has the same parent and the same form (seen with a subagent's `sleep 40`,
# 2026-11-22).
SNAPSHOT = "shell-snapshots/snapshot-"
# A subagent's transcript in the folder `ID/subagents` beside its session's.
SUBAGENT = "agent-*.jsonl"
# The subagents' transcripts of a folder, in order, with the folder's stamp they were listed at.
type Listed = tuple[FolderStamp, tuple[Path, ...]]


def signs_of(transcript: Transcript, table: claude_processes.Table) -> Signs:
    """The signs of `transcript`, read now; `Signs(read=False)` when its process does not
    read."""
    path = Path(transcript.path)
    pids = claude_processes.pids_of(path, transcript.claude)
    commands = claude_processes.children(table, pids)
    sign = newest_sign(path)
    if commands is None:
        return Signs(sign=sign, read=False)
    newest = claude_tail.file_turn(path)
    return Signs(
        sign=sign,
        shell=any(SNAPSHOT in command for command in commands),
        turn=newest.turn,
        ended=newest.ended,
        limit=newest.limit,
        api_error=newest.api_error,
        interrupted=newest.interrupted,
    )


def newest_sign(path: Path) -> datetime | None:
    """The newest sign of the transcript at `path` and of its subagents."""
    subagents = SUBAGENTS.of(path.with_suffix("") / "subagents")
    signs = (claude_tail.file_sign(each) for each in (path, *subagents))
    return max((sign for sign in signs if sign is not None), default=None)


@dataclass
class Subagents:
    """The subagents' transcripts of each folder `ID/subagents`, in order, with the folder's
    stamp they were listed at, for every thread of the process. At `claude_tail.LIMIT` folders
    the whole is dropped and listed again."""

    held: dict[Path, Listed] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def of(self, folder: Path) -> tuple[Path, ...]:
        """The subagents' transcripts in `folder`, listed again only when its stamp moved: a
        file made, removed or renamed in it moves its modification time, and a folder made
        again is a new inode; none for a folder that is not there, or that does not list, and
        then kept by nothing. The stamp is read before the list, so a file made between the two
        moves it again."""
        stamp = folder_stamp(folder)
        if stamp is None:
            return ()
        with self.lock:
            kept = self.held.get(folder)
        if kept is not None and kept[0] == stamp:
            return kept[1]
        try:
            entries = tuple(folder.iterdir())
        except OSError:
            return ()
        found = tuple(sorted(path for path in entries if path.match(SUBAGENT)))
        with self.lock:
            if len(self.held) >= claude_tail.LIMIT:
                self.held.clear()
            self.held[folder] = (stamp, found)
        return found


SUBAGENTS = Subagents()
