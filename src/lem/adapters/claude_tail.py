"""A Claude Code transcript read from its end, for the `Harness` port on Claude Code
(`harness_claude`).

The newest records are at a transcript's end, and a long session's transcript runs to many
megabytes, so the signs read it from its end, a block at a time, and stop at the first record
that answers (`claude_turns`). The newest turn, the moment it ended and the plan limit that
ended it come from the one record that decides the turn, in one read, with whether that record
is an API error and whether it is an interrupt. A file that does not read gives no sign, no turn,
no moment and no limit.

Each answer depends on the file's bytes alone, so it is kept while the file's stamp (inode, size,
modification time) stays, and read again when Claude Code appends to it (`Kept`). A read that
fails is kept by nothing and read again at the next call: a session that waits for the plan limit
writes nothing, and one failed read kept under its stamp would hide the limit while it waits. The
process of a transcript is no file's, and its signs read it fresh (`claude_signs`).
"""

import threading
from contextlib import closing, contextmanager
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from lem.adapters import claude_transcript, claude_turns
from lem.store.survey import Stamp, stamped

if TYPE_CHECKING:
    from collections.abc import Callable, Generator, Iterable, Iterator
    from datetime import datetime
    from pathlib import Path

    from lem.ports.harness import Limit

# How much of a file is read at a time from its end, in bytes (`signs.BLOCK` on `main`, a guess).
BLOCK = 65536
# The most files whose answers are kept; past it they are all read again: the measuring world of
# task lighter-board-server holds 36 live sessions with their subagents (2026-12-12), a guess.
LIMIT = 4096


class Newest(NamedTuple):
    """The session's newest turn: whether it runs or ended, None when no record decides; the
    moment it ended, None while it runs, when no record decides, or when the time of the record
    that ended it does not read; the plan limit that ended it, None for any other end;
    whether the record that decides it is an API error, the limit's or another; and whether it
    is an interrupt."""

    turn: claude_turns.Turn | None = None
    ended: datetime | None = None
    limit: Limit | None = None
    api_error: bool = False
    interrupted: bool = False


def tail_lines(path: Path, block: int = BLOCK) -> Generator[bytes]:
    """The lines of the file from its end to its start, read `block` bytes at a time; each
    line is cut from its block only when it is reached, since a reader stops at the first
    record that answers, near the end."""
    with path.open("rb") as stream:
        end = stream.seek(0, 2)
        rest = b""
        while end > 0:
            start = max(0, end - block)
            stream.seek(start)
            chunk = stream.read(end - start) + rest
            end = start
            # The first piece may be the end of a line that starts in the block before.
            rest = yield from backwards(chunk)
            if not start:
                yield rest


def backwards(chunk: bytes) -> Generator[bytes, None, bytes]:
    """The lines of `chunk` after its first line break, from its end; its first piece, which
    holds no line break."""
    stop = len(chunk)
    cut = chunk.rfind(b"\n", 0, stop)
    while cut >= 0:
        yield chunk[cut + 1 : stop]
        stop = cut
        cut = chunk.rfind(b"\n", 0, stop)
    return chunk[:stop]


@contextmanager
def newest_first(path: Path) -> Generator[Iterator[claude_transcript.Entry]]:
    """The records of the file, newest first, read as they are reached; the file is closed
    when the block ends."""
    lines = tail_lines(path)
    with closing(lines):
        yield claude_transcript.entries(lines)


@dataclass
class Kept[Answer]:
    """What `read` gave for each file, with the file's stamp (inode, size and modification
    time) taken before that read, for every thread of the process: the same stamp is the same
    bytes, so the same answer. A read that raises `OSError` gives `failed`, and is kept by
    nothing. At `LIMIT` files the whole is dropped and read again."""

    read: Callable[[Path], Answer]
    failed: Answer
    held: dict[Path, tuple[Stamp, Answer]] = field(default_factory=dict)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def of(self, path: Path) -> Answer:
        """What `read` gives for the file at `path` now: kept while its stamp stays, else
        read again; a file with no stamp, or one that does not read, is kept by nothing."""
        stamp = stamped(path)
        with self.lock:
            kept = self.held.get(path)
        if stamp is not None and kept is not None and kept[0] == stamp:
            return kept[1]
        try:
            found = self.read(path)
        except OSError:
            return self.failed
        if stamp is None:
            return found
        with self.lock:
            if len(self.held) >= LIMIT:
                self.held.clear()
            self.held[path] = (stamp, found)
        return found


def file_sign(path: Path) -> datetime | None:
    """The newest sign of the transcript at `path`; None when it does not read. Kept while the
    file's stamp stays (`Kept`)."""
    return SIGNS.of(path)


def file_turn(path: Path) -> Newest:
    """Whether the newest turn of the transcript at `path` runs, the moment it ended and the
    plan limit that ended it; none of them when the file does not read. Kept while the file's
    stamp stays (`Kept`)."""
    return TURNS.of(path)


def read_sign(path: Path) -> datetime | None:
    """The newest sign of the transcript at `path`, read now from its end; `OSError` when it
    does not read."""
    with newest_first(path) as records:
        return claude_turns.newest_sign(records)


def read_turn(path: Path) -> Newest:
    """The newest turn of the transcript at `path`, read now from its end; `OSError` when it
    does not read."""
    with newest_first(path) as records:
        return newest_turn(records)


def newest_turn(records: Iterable[claude_transcript.Entry]) -> Newest:
    """The newest turn of `records`, newest first, the moment of the record that decides it
    when that record says the turn ended, the plan limit that record stands for, whether it is
    an API error and whether it is an interrupt."""
    found = claude_turns.turn_of(records)
    if found is None:
        return Newest()
    ended = found.at if found.turn == "ended" else None
    return Newest(
        turn=found.turn,
        ended=ended,
        limit=found.limit,
        api_error=found.api_error,
        interrupted=found.interrupted,
    )


SIGNS = Kept(read_sign, failed=None)
TURNS = Kept(read_turn, failed=Newest())
