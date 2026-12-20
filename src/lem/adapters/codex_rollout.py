"""Events written by the Codex CLI. Only records with the requested shape can supply evidence."""

from contextlib import closing
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_tail
from lem.ports.harness import Signs
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path


class Row(Frozen, frozen=True, kw_only=True):
    """Each native record wraps its typed payload."""

    kind: str = msgspec.field(name="type")
    timestamp: Moment
    payload: msgspec.Raw


class Event(Frozen, frozen=True, kw_only=True):
    """A native event in the main thread."""

    kind: str = msgspec.field(default="", name="type")
    turn_id: str | None = None


class Meta(Frozen, frozen=True, kw_only=True):
    """The session that owns this rollout. Child agents have their own native ids."""

    id: str
    parent_thread_id: str | None = None
    source: msgspec.Raw = msgspec.Raw(b"null")
    thread_source: str | None = None


def decoded[Shape](raw: bytes | msgspec.Raw, shape: type[Shape]) -> Shape | None:
    """Read the fields a caller needs. An unknown record cannot prove a fact."""
    try:
        return msgspec.json.decode(raw, type=shape)
    except msgspec.DecodeError:
        return None


def header(path: Path) -> Meta | None:
    """The session identities in a file's own first record."""
    try:
        with path.open("rb") as stream:
            first = decoded(stream.readline(), Row)
    except OSError:
        return None
    return (
        decoded(first.payload, Meta) if first and first.kind == "session_meta" else None
    )


def main_sign(path: Path) -> Moment | None:
    """The newest readable timestamp in the main rollout."""
    try:
        with closing(claude_tail.tail_lines(path)) as lines:
            return next(
                (row.timestamp for line in lines if (row := decoded(line, Row))), None
            )
    except OSError:
        return None


def turn(row: Row, latest: Moment | None) -> Signs | None:
    """The native event that proves the latest turn started or ended."""
    event = decoded(row.payload, Event) if row.kind == "event_msg" else None
    if event and event.kind in {"task_complete", "turn_aborted"}:
        return Signs(
            sign=latest,
            turn="ended",
            ended=row.timestamp,
            interrupted=event.kind == "turn_aborted",
            read=False,
        )
    if event and event.kind == "task_started":
        return Signs(sign=latest, turn="runs", read=False)
    return None


def rows(lines: Iterable[bytes]) -> Iterable[Row]:
    """The records with readable timestamps and payloads."""
    return (row for line in lines if (row := decoded(line, Row)) is not None)


def signs(path: Path) -> Signs:
    """A rollout tells the last known turn. It cannot prove the absence of a live shell.

    An asynchronous shell can outlive a turn. Keep the process observation unreadable so
    the guard cannot restart this task from its transcript alone.
    """
    latest = main_sign(path)
    unknown = Signs(sign=latest, read=False)
    try:
        with closing(claude_tail.tail_lines(path)) as lines:
            turns = (turn(row, latest) for row in rows(lines))
            return next((seen for seen in turns if seen), unknown)
    except OSError:
        return unknown
