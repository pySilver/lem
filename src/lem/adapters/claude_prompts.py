"""The prompts of a Claude Code transcript, and whether a person typed each: the one reader of a
prompt's origin, for the correction worker (`claude_turn_origin`) and every later reader of the
owner's typed words.

A prompt is a `user` record with words that opens a turn. A tool's result is a `user` record
too, and so is a skill's text, which is `isMeta`; both carry the `promptId` of the prompt that
opened their turn and come after it (read in the owner's transcripts, Claude Code 2.1.337,
2026-12-07). So the first record of each `promptId` with words is the prompt, and a record with
no `promptId` (a Claude Code before the key) is a prompt when it has words; a subagent's record
(a sidechain) and a compaction's summary are none.

The forms of a prompt's origin, from the owner's transcripts of Claude Code 2.1.332 to 2.1.337,
the 7 days to 2026-12-07 (counted by the task night-and-retro-from-his-questions): typed,
`turnOrigin` `human` and `origin.kind` `human` (591, of which 238 are Lem's first messages to a
task's session); scheduled, `turnOrigin` `scheduled` and `isMeta` (263); a peer's, `turnOrigin`
`peer` and `isMeta` (1425); a plugin's, `turnOrigin` `system` and `origin.kind` `plugin` (162); a
task's notification, `turnOrigin` `task_notification` (1979). A person typed a prompt that is not
`isMeta`, whose `turnOrigin` and `origin.kind` are `human` or absent (a Claude Code before the
keys), and that is not Lem's first prompt of a session it opened as the session's first prompt:
`Read .../.lem/state/tasks/SLUG/FILE.md and follow it.`, the task's session with `session.md`
(`claude_transcript.LAUNCH`) and the plan talk's pair with `talk-brief.md`
(`skills/lem/harness/claude-code/plan-talk.md`; 9 such first prompts of the owner's sessions of
this repository on 2026-12-07 read as typed before this form, `lem corrections said`). A key
Lem cannot read makes the record no prompt: a wrong guess this way is a judgment of the owner's
words, never a drop of them.
"""

import re
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_transcript

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

HUMAN = "human"
# Lem's first prompt of a session it opens for a task, whatever brief of the task's folder it
# names; `claude_transcript.LAUNCH` is the one of the task's own session, which names its task.
BRIEFED = re.compile(
    r"Read [^\n]*/\.lem/state/tasks/[a-z0-9]+(?:-[a-z0-9]+)*/[A-Za-z0-9._-]+\.md and "
    r"follow it\."
)
TOOL_RESULT = "tool_result"


class Source(msgspec.Struct, frozen=True, kw_only=True):
    """Where a prompt came from, as its `origin` names it."""

    kind: str | None = None


class Prompt(msgspec.Struct, frozen=True, kw_only=True):
    """One record of a transcript, as far as a prompt's origin needs it, with the folder its
    session ran in and the session's id, which a reader of the owner's words names."""

    kind: str = msgspec.field(default="", name="type")
    timestamp: str | None = None
    cwd: str | None = None
    session: str | None = msgspec.field(default=None, name="sessionId")
    meta: bool = msgspec.field(default=False, name="isMeta")
    sidechain: bool = msgspec.field(default=False, name="isSidechain")
    compacted: bool = msgspec.field(default=False, name="isCompactSummary")
    prompt_id: str | None = msgspec.field(default=None, name="promptId")
    turn_origin: str | None = msgspec.field(default=None, name="turnOrigin")
    source: Source | str | None = msgspec.field(default=None, name="origin")
    message: claude_transcript.Message | None = None


def prompt_of(line: bytes) -> Prompt | None:
    """The record of one line, or None for a line that is no record or does not read."""
    try:
        return msgspec.json.decode(line, type=Prompt)
    except msgspec.DecodeError:
        return None


def words_of(prompt: Prompt) -> str | None:
    """The words of a `user` record: its content when that is a text, else its text blocks
    joined by line ends, past a picture; None for a record that holds a tool's result or no
    words."""
    body = prompt.message.body if prompt.message else None
    if isinstance(body, str):
        return body or None
    parts = body or ()
    if any(part.kind == TOOL_RESULT for part in parts):
        return None
    texts = [part.text for part in parts if part.kind == "text" and part.text]
    return "\n".join(texts) if texts else None


def opening(lines: Iterable[bytes]) -> Iterator[tuple[Prompt, str]]:
    """Each prompt of the transcript's `lines` with its words, in order: the first record with
    words of each `promptId`, and each record with words and no `promptId`."""
    ids: set[str] = set()
    for prompt, words in worded(lines):
        if prompt.prompt_id in ids:
            continue
        if prompt.prompt_id:
            ids.add(prompt.prompt_id)
        yield prompt, words


def worded(lines: Iterable[bytes]) -> Iterator[tuple[Prompt, str]]:
    """Each `user` record of the main thread with words, in order, but a compaction's
    summary."""
    for line in lines:
        prompt = prompt_of(line)
        if (
            prompt is None
            or prompt.kind != "user"
            or prompt.sidechain
            or prompt.compacted
        ):
            continue
        words = words_of(prompt)
        if words is not None:
            yield prompt, words


def by_person(prompt: Prompt, words: str, *, first: bool) -> bool:
    """Whether a person typed the prompt with the words `words`; `first` when it is the
    session's first prompt that is not `isMeta`, where Lem's launch line is Lem's."""
    source = prompt.source
    kind = source.kind if isinstance(source, Source) else source
    if (
        prompt.meta
        or prompt.turn_origin not in {None, HUMAN}
        or kind not in {None, HUMAN}
    ):
        return False
    return not (first and BRIEFED.fullmatch(words.strip()))
