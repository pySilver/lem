"""The transcripts of a checkout's task sessions that the scan reads: each path of every task's
`sessions.jsonl` once, with the task it counts for, as the harness of the line's agent keeps
them (`adapters/harness_claude.py` and `harness_codex.py`, `transcripts`): by its first
prompt, else by the line's task. A line of the release before names no agent, and is
Claude Code's.

A transcript counts when its file changed at or after the checkout's `since`, or always for the
first scan of a checkout; a file that is not there is passed over, since nothing of it can be
read. A path logged twice, by a resume or a fork, is listed once, with its first line's session
id. The owner's own session that shaped a task here is listed once for each task it shaped, by
that task, with the part of it the scan reads (`windows.py`).
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import claude_transcript, codex_messages
from lem.addons.scan import windows
from lem.kernel import clock
from lem.records.scan_reads import Transcript
from lem.store import sessions

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.sessions import SessionLine


def changed(path: Path) -> Moment | None:
    """When the file at `path` last changed, None when it is not there."""
    try:
        return clock.of_seconds(path.stat().st_mtime)
    except OSError:
        return None


def counted(
    line: SessionLine, since: Moment | None, window: windows.Window | None = None
) -> Transcript | None:
    """The transcript of the session `line` when it changed since `since`, else None; a here
    session's within its `window`."""
    path = Path(line.transcript)
    moment = changed(path)
    if moment is None or (since is not None and moment < since):
        return None
    if window is not None:
        return windows.within(line, since, window)
    reader = codex_messages if line.agent == "codex" else claude_transcript
    task = reader.task_named(path) or line.task
    return Transcript(path=line.transcript, task=task, claude=line.claude)


def transcripts_of(state: Path, since: Moment | None) -> tuple[Transcript, ...]:
    """Each transcript of the state folder's task sessions changed since `since`, once, by the
    time its first session started."""
    seen: set[tuple[str, str | None]] = set()
    found: list[Transcript | None] = []
    for line in sessions.logged(state):
        window = windows.window_of(state, line)
        key = (line.transcript, line.task if window else None)
        if key not in seen:
            seen.add(key)
            found.append(counted(line, since, window))
    return tuple(one for one in found if one is not None)
