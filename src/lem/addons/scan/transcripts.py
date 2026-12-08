"""The transcripts of a checkout's task sessions that the scan reads: each path of every task's
`sessions.jsonl` once, with the task it counts for, as the harness on Claude Code keeps them
(`adapters/harness_claude.py`, `transcripts`): by its first prompt, else by the line's task.

A transcript counts when its file changed at or after the checkout's `since`, or always for the
first scan of a checkout; a file that is not there is passed over, since nothing of it can be
read. A path logged twice, by a resume or a fork, is listed once, with its first line's Claude
Code id.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import claude_transcript, harness_claude
from lem.kernel import clock
from lem.records.scan_reads import Transcript

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.sessions import SessionLine


def changed(path: Path) -> Moment | None:
    """When the file at `path` last changed, None when it is not there."""
    try:
        return clock.of_seconds(path.stat().st_mtime)
    except OSError:
        return None


def counted(line: SessionLine, since: Moment | None) -> Transcript | None:
    """The transcript of the session `line` when it changed since `since`, else None."""
    path = Path(line.transcript)
    moment = changed(path)
    if moment is None or (since is not None and moment < since):
        return None
    task = claude_transcript.task_named(path) or line.task
    return Transcript(path=line.transcript, task=task, claude=line.claude)


def transcripts_of(state: Path, since: Moment | None) -> tuple[Transcript, ...]:
    """Each transcript of the state folder's task sessions changed since `since`, once, by the
    time its first session started."""
    seen: set[str] = set()
    found: list[Transcript] = []
    for line in harness_claude.logged(state):
        if line.transcript in seen:
            continue
        seen.add(line.transcript)
        one = counted(line, since)
        if one is not None:
            found.append(one)
    return tuple(found)
