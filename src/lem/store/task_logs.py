"""The two logs of the state folder whose lines name a task: `settled.jsonl` (`count.py`) and
`merge-line.jsonl` (`app/landing/merge_line.py`).

A writer appends one framed line in one `os.write` under a short lock of the log's own, in the
workspace's locks folder; the prune's removal of a deleted task's lines (`without`) takes the
same lock over its read of the log, the write of the lines it keeps to a new file and the rename
of that file over the log, so a line appended in between is never lost. A line goes only when
its `task` is a deleted task and its `at` is not after the moment that task's folder left
`tasks/`: a line of a new task of the same slug, which opens after that moment, stays. A line
that does not read as one with a task and a moment stays too.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files, locks
from lem.records.base import Frozen, Moment
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime
    from pathlib import Path

SETTLED = "settled.jsonl"
MERGE_LINE = "merge-line.jsonl"
LOGS = (SETTLED, MERGE_LINE)


class Line(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=False):
    """What the removal reads of a line of either log: its task and its moment."""

    task: str
    at: Moment


def lock_of(state: Path, name: str) -> Path:
    """The short lock of the log `name` of `state`: `settled.lock`, `merge-line.lock`."""
    stem = name.removesuffix(".jsonl")
    return places.locks_folder(state) / f"{stem}.lock"


def appended(state: Path, name: str, body: bytes) -> None:
    """Append `body` as one framed line of the log `name`, under the log's lock."""
    with locks.held(lock_of(state, name)):
        files.append_frame(state / name, body)


def without(
    state: Path, name: str, bounds: Mapping[str, datetime], *, dry: bool
) -> int:
    """Remove from the log `name` each line whose task is a key of `bounds` and whose moment is
    not after its bound, under the log's lock; how many lines went, or in a dry run would go.
    A log that is not there has none."""
    path = state / name
    with locks.held(lock_of(state, name)):
        try:
            body = path.read_bytes()
        except FileNotFoundError:
            return 0
        lines = [raw for raw in body.split(b"\n") if raw.strip()]
        kept = [raw for raw in lines if not bound_by(raw, bounds)]
        gone = len(lines) - len(kept)
        if gone and not dry:
            files.write_whole(path, b"".join(map(framed, kept)))
            path.chmod(files.APPEND_MODE)
        return gone


def framed(raw: bytes) -> bytes:
    """A kept line as an append frames it: a line end, the line and a line end."""
    return b"".join((b"\n", raw, b"\n"))


def bound_by(raw: bytes, bounds: Mapping[str, datetime]) -> bool:
    """Whether the line `raw` names a task of `bounds` at a moment not after its bound."""
    try:
        line = msgspec.json.decode(raw, type=Line)
    except msgspec.DecodeError:
        return False
    bound = bounds.get(line.task)
    return bound is not None and line.at <= bound
