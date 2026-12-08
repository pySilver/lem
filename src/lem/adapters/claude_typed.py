"""What the owner typed in one Claude Code transcript of a repository: each prompt that the
correction worker's test of a prompt's origin gives to a person (`claude_prompts.by_person`),
and each message a person sent while a turn ran (`claude_prompts.Queued.said`), whose `cwd` is
in the repository and whose moment is in the window.

A scheduled prompt, a peer's or a plugin's turn, a task's notification and Lem's launch line as
a session's first prompt are none of his. A slash command is kept as he typed it, `/lem ARGS`
(`claude_talk.typed`). The output of a shell command or a local command that Claude Code puts
into a prompt of his (`<bash-stdout>`, `<local-command-stdout>`, read in the owner's transcripts
of 2026-12-07) is no words of his, and is left out.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_prompts, claude_talk
from lem.ports.said import Said

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from lem.adapters.said_reach import Window, Within

# How a prompt starts that holds only a command's output.
OUTPUTS = (
    "<bash-stdout>",
    "<bash-stderr>",
    "<local-command-stdout>",
    "<local-command-stderr>",
    "<local-command-caveat>",
)


def persons(lines: Iterable[bytes]) -> Iterator[tuple[claude_prompts.Prompt, str]]:
    """Each prompt of the transcript's `lines` that a person typed, and each message a person
    sent while a turn ran, with its words, in order: the session's first prompt that is not
    `isMeta` is the one where Lem's launch line is Lem's, as the correction worker's test reads
    it (`claude_turn_origin.origin_in`), and a message sent while a turn ran is never that
    prompt."""
    first: claude_prompts.Prompt | None = None
    for prompt, words in claude_prompts.opening(lines, queued=True):
        if first is None and prompt.kind == "user" and not prompt.meta:
            first = prompt
        if claude_prompts.by_person(prompt, words, first=prompt is first):
            yield prompt, words


def typed_in(
    lines: Iterable[bytes], window: Window, within: Within, task: str | None
) -> Iterator[Said]:
    """Each prompt the owner typed in the transcript's `lines`, and each message he sent while
    a turn ran, in order, in the session of the task `task` (None for a session of no task)."""
    for prompt, words in persons(lines):
        said = said_of(prompt, words, window, within)
        if said:
            yield msgspec.structs.replace(said, task=task)


def said_of(
    prompt: claude_prompts.Prompt, words: str, window: Window, within: Within
) -> Said | None:
    """The entry of the prompt `prompt` with the words `words`, or None for one out of the
    window or the repository, or with no words of his."""
    at = window.kept(prompt.timestamp)
    text, _ = claude_talk.typed(words)
    if at is None or not text or text.startswith(OUTPUTS):
        return None
    if not within.holds(prompt.cwd):
        return None
    return Said(channel="typed", at=at, text=text, session=prompt.session)
