"""What Lem wrote about a session's task into the session's Claude Code transcript, which stays
after the task's folder is gone (`model/owner/placed.py`; the proof of the owner's typed word,
`app/owner/word_typed.py`): Lem's launch line, or a brainstorm's brief, as the session's first
prompt (`claude_transcript.holder`), and the session-start hook's mark at each start
(`hooks/start_mark.py`).

Claude Code keeps a SessionStart hook's context as an `attachment` record with `hookEvent`
`SessionStart`: `hook_success` with the context as `content` for a hook that prints plain text,
and `hook_additional_context` with the context in a `content` list for one that prints JSON. A
`/clear` starts a new transcript whose marks come before its `/clear` record but a moment after
it by their `timestamp`, and a resume appends to the same transcript (Claude Code 2.1.346, a
probe on the owner's Mac, 2026-12-14). So the first start is told by the order of the lines, not
by the moments: its mark comes before any prompt, of whatever origin.

A `hook_success` record names its start as `hookName` `SessionStart:SOURCE`, with `startup`,
`resume`, `compact` or `clear` as SOURCE (the owner's transcripts, 2026-12-14: 37 `startup`, 2
`resume` and 346 `compact`). A `hook_additional_context` record names no source (`hookName`
`SessionStart`): it comes after the `hook_success` record, with an empty `content`, of each hook of
the same start, so it takes the source of the last record before it that names one (Claude Code
2.1.346, `claude -p` with a hook that printed JSON, 2026-12-14). A resume or a compaction is no
first start: a conversation that `/clear` started before Lem wrote a mark holds no mark, and a
resume of it writes the first.
"""

from typing import TYPE_CHECKING, NamedTuple

import msgspec

from lem.adapters import claude_prompts, claude_transcript
from lem.adapters.claude_typed import transcript_lines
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
# The key of a record's type and of an attachment's.
TYPE = "type"
STARTS = b'"SessionStart"'
# The sources of a session-start hook that start a conversation: a new session, or `/clear`.
FIRST_STARTS = frozenset((f"{START}:startup", f"{START}:clear"))
# The record types a prompt of any origin is kept as: a turn's `user` record, and a message
# sent while a turn ran (`claude_prompts.QUEUED`).
PROMPTS = (b'"user"', b'"queued_command"')


class Hooked(msgspec.Struct, frozen=True, kw_only=True):
    """A hook's attachment: its type, its event, its hook's name (`SessionStart:SOURCE`, or
    `SessionStart` alone for a JSON hook's context), and the context it kept (a text, or a list
    of texts)."""

    kind: str = msgspec.field(default="", name=TYPE)
    event: str = msgspec.field(default="", name="hookEvent")
    name: str = msgspec.field(default="", name="hookName")
    said: msgspec.Raw = msgspec.field(default=msgspec.Raw(b"null"), name="content")


class Started(msgspec.Struct, frozen=True, kw_only=True):
    """A record of the transcript, as far as a session-start hook's context needs it."""

    kind: str = msgspec.field(default="", name=TYPE)
    timestamp: str | None = None
    sidechain: bool = msgspec.field(default=False, name="isSidechain")
    attachment: Hooked | None = None


class Entered(msgspec.Struct, frozen=True, kw_only=True):
    """What an attachment record holds, as far as a message sent while a turn ran needs it."""

    kind: str = msgspec.field(default="", name=TYPE)


class Turned(msgspec.Struct, frozen=True, kw_only=True):
    """A record of the transcript, as far as a prompt of any origin needs it."""

    kind: str = msgspec.field(default="", name=TYPE)
    sidechain: bool = msgspec.field(default=False, name="isSidechain")
    compacted: bool = msgspec.field(default=False, name="isCompactSummary")
    attachment: Entered | None = None


def placing(environ: Mapping[str, str]) -> Placing:
    """What Lem wrote about its task into the Claude Code session this command runs in: the
    task its launch line and its marks name, and whether its first mark, at its first start and
    before any prompt, is the mark of a session with no task (`model/owner/placed.py`)."""
    return placing_of(transcript_lines(environ))


def placing_of(lines: list[bytes]) -> Placing:
    """What Lem wrote about its task into the transcript of `lines`."""
    marks = tuple(marks_in(lines))
    names = tuple(mark.named() for mark in marks if mark.task)
    return Placing(names=launched(lines) + names, free=free(marks, lines))


class Mark(NamedTuple):
    """A mark of the session-start hook: its line, its moment, the task it names (empty for a
    session with no task), and whether a start of a conversation wrote it (`FIRST_STARTS`)."""

    line: int
    at: datetime
    task: str
    first_start: bool

    def named(self) -> Named:
        """The task the mark names, at its moment."""
        return Named(at=self.at, task=self.task)


def marks_in(lines: list[bytes]) -> Iterator[Mark]:
    """Each mark of the session-start hook in `lines`, in order, each with the start the last
    record of a session-start hook that names its source names."""
    start = ""
    for index, line in enumerate(lines):
        record = started_of(line)
        if record is None or record.attachment is None:
            continue
        if record.attachment.name != START:
            start = record.attachment.name
        found = mark_of(record, start)
        if found is not None:
            yield Mark(index, *found)


def free(marks: tuple[Mark, ...], lines: list[bytes]) -> bool:
    """Whether the first of `marks` is of a session with no task, a start of a conversation
    wrote it, and it comes before any prompt in `lines`, of whatever origin."""
    if not marks:
        return False
    first = marks[0]
    before = lines[: first.line]
    return not first.task and first.first_start and not any(map(prompted, before))


def mark_of(record: Started, start: str) -> tuple[datetime, str, bool] | None:
    """The moment of the session-start hook's mark the record `record` keeps, the task it names
    (empty for a session with no task), and whether `start`, the hook's name of the start that
    wrote it, starts a conversation; None for a record with no mark."""
    at = Window(since=None).kept(record.timestamp)
    task = start_mark.named(context_of(record))
    if at is None or task is None:
        return None
    return at, task, start in FIRST_STARTS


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


def prompted(line: bytes) -> bool:
    """Whether the line `line` holds a prompt of any origin, with words or with none: a `user`
    record of the session's own thread, which is no compaction's summary, or a message sent
    while a turn ran."""
    if not any(kind in line for kind in PROMPTS):
        return False
    try:
        record = msgspec.json.decode(line, type=Turned)
    except msgspec.DecodeError:
        return False
    if record.sidechain or record.compacted:
        return False
    if record.kind == "user":
        return True
    entered = record.attachment
    return (
        record.kind == "attachment"
        and entered is not None
        and entered.kind == claude_prompts.QUEUED
    )


def launched(lines: list[bytes]) -> tuple[Named, ...]:
    """The task that Lem's launch line, or a brainstorm's brief, names as the session's first
    prompt, with its moment and its kind; none for a session whose first prompt is neither (a
    conversation that `/clear` started has none). A brainstorm's companion holds the task of
    its brief for the brainstorm's own acts only (`placed.briefed`), so the owner's word typed
    there proves no other act."""
    prompts = claude_prompts.opening(lines, queued=True)
    first = next((entry for entry in prompts if opens(entry[0])), None)
    if first is None:
        return ()
    named = claude_transcript.holder(first[1])
    at = Window(since=None).kept(first[0].timestamp)
    if named is None or at is None:
        return ()
    return (Named(at=at, task=named.task, brief=named.brief),)


def opens(prompt: claude_prompts.Prompt) -> bool:
    """Whether `prompt` can be the session's first prompt: a `user` record that is not
    `isMeta`."""
    return prompt.kind == "user" and not prompt.meta
