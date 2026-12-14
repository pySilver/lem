"""What Lem wrote about a session's task into the session's Claude Code transcript, which stays
after the task's folder is gone (`model/owner/placed.py`; the proof of the owner's typed word,
`app/owner/word_typed.py`): Lem's launch line as the session's first prompt, and the
session-start hook's mark at each start (`hooks/start_mark.py`).

Claude Code keeps a SessionStart hook's context as an `attachment` record with `hookEvent`
`SessionStart`: `hook_success` with the context as `content` for a hook that prints plain text,
and `hook_additional_context` with the context in a `content` list for one that prints JSON. A
`/clear` starts a new transcript whose marks come before its `/clear` record but a moment after
it by their `timestamp`, and a resume appends to the same transcript (Claude Code 2.1.346, a
probe on the owner's Mac, 2026-12-14). So the first start is told by the order of the lines, not
by the moments.
"""

from typing import TYPE_CHECKING, NamedTuple

import msgspec

from lem.adapters import claude_prompts, claude_transcript
from lem.adapters.claude_typed import persons, transcript_lines
from lem.adapters.said_reach import Window
from lem.hooks import start_mark
from lem.model.owner.placed import Named, Placing

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping
    from datetime import datetime

# What a session-start hook's attachment keeps: a text, or a list of texts.
type Context = str | list[str] | None
# The attachments that hold a session-start hook's context.
CONTEXTS = frozenset(("hook_success", "hook_additional_context"))
START = "SessionStart"
STARTS = b'"SessionStart"'


class Hooked(msgspec.Struct, frozen=True, kw_only=True):
    """A hook's attachment: its type, its event, and the context it kept (a text, or a list of
    texts)."""

    kind: str = msgspec.field(default="", name="type")
    event: str = msgspec.field(default="", name="hookEvent")
    said: msgspec.Raw = msgspec.field(default=msgspec.Raw(b"null"), name="content")


class Started(msgspec.Struct, frozen=True, kw_only=True):
    """A record of the transcript, as far as a session-start hook's context needs it."""

    kind: str = msgspec.field(default="", name="type")
    timestamp: str | None = None
    sidechain: bool = msgspec.field(default=False, name="isSidechain")
    attachment: Hooked | None = None


def placing(environ: Mapping[str, str]) -> Placing:
    """What Lem wrote about its task into the Claude Code session this command runs in: the
    task its launch line and its marks name, and whether its first mark, before any message the
    owner typed, is the mark of a session with no task (`model/owner/placed.py`)."""
    return placing_of(transcript_lines(environ))


def placing_of(lines: list[bytes]) -> Placing:
    """What Lem wrote about its task into the transcript of `lines`."""
    marks = tuple(marks_in(lines))
    names = tuple(mark.named() for mark in marks if mark.task)
    return Placing(names=launched(lines) + names, free=free(marks, lines))


class Mark(NamedTuple):
    """A mark of the session-start hook: its line, its moment, and the task it names (empty
    for a session with no task)."""

    line: int
    at: datetime
    task: str

    def named(self) -> Named:
        """The task the mark names, at its moment."""
        return Named(at=self.at, task=self.task)


def marks_in(lines: list[bytes]) -> Iterator[Mark]:
    """Each mark of the session-start hook in `lines`, in order."""
    for index, line in enumerate(lines):
        found = mark_in(line)
        if found is not None:
            yield Mark(index, *found)


def free(marks: tuple[Mark, ...], lines: list[bytes]) -> bool:
    """Whether the first of `marks` is of a session with no task and comes before any message
    the owner typed in `lines`."""
    if not marks:
        return False
    first = marks[0]
    return not first.task and first.line < first_typed(lines)


def mark_in(line: bytes) -> tuple[datetime, str] | None:
    """The moment of the session-start hook's mark the line `line` keeps and the task it names
    (empty for a session with no task); None for any other line."""
    record = started_of(line)
    if record is None:
        return None
    at = Window(since=None).kept(record.timestamp)
    task = start_mark.named(context_of(record))
    return None if at is None or task is None else (at, task)


def started_of(line: bytes) -> Started | None:
    """The record of a session-start hook's context on the line `line`, of the session's own
    thread; None for any other line."""
    if STARTS not in line:
        return None
    try:
        record = msgspec.json.decode(line, type=Started)
    except msgspec.DecodeError:
        return None
    hooked = record.attachment
    if record.sidechain or hooked is None:
        return None
    return record if hooked.kind in CONTEXTS and hooked.event == START else None


def context_of(record: Started) -> str:
    """The context a session-start hook's record keeps: its text, or its texts joined by line
    ends."""
    hooked = record.attachment
    try:
        kept = msgspec.json.decode(hooked.said if hooked else b"null", type=Context)
    except msgspec.DecodeError:
        return ""
    return "\n".join(kept) if isinstance(kept, list) else kept or ""


def first_typed(lines: list[bytes]) -> int:
    """The index of the first line of `lines` that holds a message the owner typed, as
    `persons` reads them; the number of lines when none does."""
    found = next(persons(lines), None)
    if found is None:
        return len(lines)
    prompt = found[0]
    at = (
        index
        for index, line in enumerate(lines)
        if claude_prompts.Prompt.read(line) == prompt
    )
    return next(at, len(lines))


def launched(lines: list[bytes]) -> tuple[Named, ...]:
    """The task that Lem's launch line names as the session's first prompt, with its moment;
    none for a session whose first prompt is no launch line (a conversation that `/clear`
    started has none)."""
    prompts = claude_prompts.opening(lines, queued=True)
    first = next((entry for entry in prompts if opens(entry[0])), None)
    if first is None:
        return ()
    found = claude_transcript.LAUNCH.fullmatch(first[1].strip())
    at = Window(since=None).kept(first[0].timestamp)
    if found is None or at is None:
        return ()
    return (Named(at=at, task=found["slug"]),)


def opens(prompt: claude_prompts.Prompt) -> bool:
    """Whether `prompt` can be the session's first prompt: a `user` record that is not
    `isMeta`."""
    return prompt.kind == "user" and not prompt.meta
