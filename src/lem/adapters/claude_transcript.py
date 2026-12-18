"""The records of a Claude Code transcript, and its first prompt, for the `Harness` port on
Claude Code (`harness_claude`).

A transcript is one JSON record a line (`FOLDER/projects/NAME/ID.jsonl`). A record is read as
`Entry`, past every key Lem does not read, its time as text, so that a time that does not read
drops no record; a line that is no such record is passed over. The first
prompt is the first `user` record that is not `isMeta`. A task's session starts with the launch
line `Read .../.lem/state/tasks/SLUG/session.md and follow it.`, so a transcript whose first
prompt is that line, whole, is that task's (the forms read on the owner's Mac with Claude Code
2.1.294 to 2.1.330, 2026-11-22 and 23).
"""

import re
from typing import TYPE_CHECKING, NamedTuple

import msgspec

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

# The launch line of a task's session (`app.sessions.brief`, `harness_claude.launch`).
LAUNCH = re.compile(
    r"Read [^\n]*/\.lem/state/tasks/(?P<slug>[a-z0-9]+(?:-[a-z0-9]+)*)/session\.md and "
    r"follow it\."
)
# The first prompt of a brainstorm's companion (`skills/lem/harness/claude-code/brainstorm.md`,
# step 2, and the Codex line of `lem seat show SLUG brainstorm`). It names the task for the
# proof of the owner's typed word only (`holder`): `task_named` and `codex_messages.task_named`
# read `LAUNCH` alone, so the companion's transcript is no task's own session.
BRAINSTORM = re.compile(
    r"Read [^\n]*/\.lem/state/tasks/(?P<slug>[a-z0-9]+(?:-[a-z0-9]+)*)/brainstorm-brief\.md "
    r"and follow it\."
)


class Holder(NamedTuple):
    """The task a first prompt names, and whether a brainstorm's brief names it (`brief`), not
    Lem's launch line."""

    task: str
    brief: bool


def holder(words: str) -> Holder | None:
    """The task whose session or brainstorm's companion a first prompt of `words`, whole,
    opened: Lem's launch line (`LAUNCH`) or a brainstorm's brief (`BRAINSTORM`), with its kind;
    None for other words. Read by the proof of the owner's typed word alone
    (`claude_placed.launched`, `codex_talk.launched`), where a brief holds its task for the
    brainstorm's own acts only (`model/owner/placed.py`, `briefed`)."""
    text = words.strip()
    for pattern in (LAUNCH, BRAINSTORM):
        found = pattern.fullmatch(text)
        if found is not None:
            return Holder(task=found["slug"], brief=pattern is BRAINSTORM)
    return None


class Part(msgspec.Struct, frozen=True, kw_only=True):
    """One part of a message: text, a tool's call by its name, a tool's result."""

    kind: str = msgspec.field(default="", name="type")
    text: str | None = None
    name: str | None = None


class Message(msgspec.Struct, frozen=True, kw_only=True):
    """A message: its content, why a reply stopped, and the model that wrote it."""

    body: str | tuple[Part, ...] | None = msgspec.field(default=None, name="content")
    stop_reason: str | None = None
    model: str | None = None


class Entry(msgspec.Struct, frozen=True, kw_only=True):
    """One record of a transcript: its type, time and message, whether it is meta, a
    subagent's (a sidechain), or a compaction's summary, and, for a reply Claude Code wrote in
    place of the model's, the API error it stands for.

    The error's keys are read as any value, so that a form of them Lem does not know drops no
    record: Claude Code writes `isApiErrorMessage` true, `error` as a word (`rate_limit`,
    `server_error`) and `apiErrorStatus` as a number, and no other form (129, 126 and 110 such
    keys, all on `assistant` records, over the 600 newest transcripts of the owner's Mac,
    2026-12-11)."""

    kind: str = msgspec.field(default="", name="type")
    timestamp: str | None = None
    meta: bool = msgspec.field(default=False, name="isMeta")
    sidechain: bool = msgspec.field(default=False, name="isSidechain")
    compacted: bool = msgspec.field(default=False, name="isCompactSummary")
    message: Message | None = None
    api_error: object = msgspec.field(default=False, name="isApiErrorMessage")
    error: object = None
    status: object = msgspec.field(default=None, name="apiErrorStatus")


def entry_of(line: bytes) -> Entry | None:
    """The record of one line, or None for a line that is no record."""
    try:
        return msgspec.json.decode(line, type=Entry)
    except msgspec.DecodeError:
        return None


def entries(lines: Iterable[bytes]) -> Iterator[Entry]:
    """Each line that is a record, in the order of `lines`, read as it is reached."""
    decoded = (entry_of(line) for line in lines if line.strip())
    return (entry for entry in decoded if entry is not None)


def prompt_text(entry: Entry) -> str:
    """The text of a prompt: its content when that is a text, its text blocks joined by line
    ends, and none for a prompt that holds a block of another kind (`tokens.first_prompt` on
    `main`)."""
    body = entry.message.body if entry.message else None
    if isinstance(body, str):
        return body
    parts = body or ()
    kinds = {part.kind for part in parts}
    if kinds - {"text"}:
        return ""
    return "\n".join(part.text or "" for part in parts)


def task_named(transcript: Path) -> str | None:
    """The slug of the task whose launch line is the transcript's first prompt, whole; None
    for a transcript that does not read, has no prompt, or starts with other words."""
    try:
        with transcript.open("rb") as lines:
            users = (entry for entry in entries(lines) if entry.kind == "user")
            prompt = next((entry for entry in users if not entry.meta), None)
    except OSError:
        return None
    found = LAUNCH.fullmatch(prompt_text(prompt)) if prompt else None
    return found["slug"] if found else None
