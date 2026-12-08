"""The prompts of a Claude Code transcript, and whether a person typed each: the one reader of a
prompt's origin, for the correction worker (`claude_turn_origin`) and every later reader of the
owner's typed words.

A prompt is a `user` record with words that opens a turn. A tool's result is a `user` record
too, and so is a skill's text, which is `isMeta`; both carry the `promptId` of the prompt that
opened their turn and come after it (read in the owner's transcripts, Claude Code 2.1.337,
2026-12-07). So the first record of each `promptId` with words is the prompt, and a record with
no `promptId` (a Claude Code before the key) is a prompt when it has words; a subagent's record
(a sidechain) and a compaction's summary are none.

A message a person sends while a turn runs opens no turn and is no `user` record: it is an
`attachment` record whose `attachment` has the type `queued_command`, his words as `prompt` (a
text, or blocks as a message's content) and `origin.kind` `human`; a task's notification, a
peer's message and an automatic continuation come the same way with another `origin.kind` (83
of his in the owner's transcripts of this repository, Claude Code 2.1.325 to 2.1.336, 2026-11-14
to 2026-12-07, none of them also a `user` record). Only a reader of his words reads them
(`queued`); the correction worker's hook runs for a prompt, and its test reads prompts only.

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
this repository on 2026-12-07 read as typed before this form, `lem corrections said`), and the
plan talk's reviewer seat in Claude Code with `You are the reviewer. Wait for the first
message.` and its words on the reply (`skills/lem/harness/claude-code/second-opinion.md`; two of
the owner's sessions of 2026-11-23 start so, with `turnOrigin` and `origin.kind` `human`). A key
Lem cannot read makes the record no prompt: a wrong guess this way is a judgment of the owner's
words, never a drop of them.
"""

import re
from typing import TYPE_CHECKING, Self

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
# How Lem's first prompt of the plan talk's reviewer seat in Claude Code starts
# (`skills/lem/harness/claude-code/second-opinion.md`); the words after it changed with the
# harness, and two forms of 2026-11-23 differ from today's.
REVIEWER = "You are the reviewer. Wait for the first message."
TOOL_RESULT = "tool_result"
QUEUED = "queued_command"

# A message's content, as a `user` record and a queued message hold it: a text, or its blocks.
type Blocks = str | tuple[claude_transcript.Part, ...] | None


class Source(msgspec.Struct, frozen=True, kw_only=True):
    """Where a prompt came from, as its `origin` names it."""

    kind: str | None = None


class Queued(msgspec.Struct, frozen=True, kw_only=True):
    """What an `attachment` record holds, as far as a message sent while a turn ran needs it:
    its type, the message's words and where it came from."""

    kind: str = msgspec.field(default="", name="type")
    words: Blocks = msgspec.field(default=None, name="prompt")
    source: Source | None = msgspec.field(default=None, name="origin")

    def said(self) -> str | None:
        """The words of a message a person sent while a turn ran, as `text_of` reads them;
        None for any other attachment."""
        human = self.source is not None and self.source.kind == HUMAN
        return text_of(self.words) if self.kind == QUEUED and human else None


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
    attachment: Queued | None = None

    @classmethod
    def read(cls, line: bytes) -> Self | None:
        """The record of one line, or None for a line that is no record or does not read."""
        try:
            return msgspec.json.decode(line, type=cls)
        except msgspec.DecodeError:
            return None

    def words(self, *, queued: bool) -> str | None:
        """The words of a `user` record, as `text_of` reads its content, or with `queued` of a
        message a person sent while a turn ran; None for any other record."""
        if self.kind == "user":
            return text_of(self.message.body if self.message else None)
        if queued and self.kind == "attachment" and self.attachment:
            return self.attachment.said()
        return None


def text_of(body: Blocks) -> str | None:
    """The words of a message's content: the content when that is a text, else its text blocks
    joined by line ends, past a picture; None for content that holds a tool's result or no
    words."""
    if isinstance(body, str):
        return body or None
    parts = body or ()
    if any(part.kind == TOOL_RESULT for part in parts):
        return None
    texts = [part.text for part in parts if part.kind == "text" and part.text]
    return "\n".join(texts) if texts else None


def opening(
    lines: Iterable[bytes], *, queued: bool = False
) -> Iterator[tuple[Prompt, str]]:
    """Each prompt of the transcript's `lines` with its words, in order: the first record with
    words of each `promptId`, and each record with words and no `promptId`; with `queued`, each
    message a person sent while a turn ran too, which has no `promptId`."""
    ids: set[str] = set()
    for prompt, words in worded(lines, queued=queued):
        if prompt.prompt_id in ids:
            continue
        if prompt.prompt_id:
            ids.add(prompt.prompt_id)
        yield prompt, words


def worded(
    lines: Iterable[bytes], *, queued: bool = False
) -> Iterator[tuple[Prompt, str]]:
    """Each `user` record of the main thread with words, in order, but a compaction's summary;
    with `queued`, each message a person sent while a turn ran too."""
    for line in lines:
        prompt = Prompt.read(line)
        if prompt is None or prompt.sidechain or prompt.compacted:
            continue
        words = prompt.words(queued=queued)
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
    said = words.strip()
    lems = BRIEFED.fullmatch(said) is not None or said.startswith(REVIEWER)
    return not (first and lems)
