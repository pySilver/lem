"""What the owner typed in one Claude Code transcript of a repository: each prompt that the
correction worker's test of a prompt's origin gives to a person (`claude_prompts.by_person`),
and each message a person sent while a turn ran (`claude_prompts.Queued.said`), whose `cwd` is
in the repository and whose moment is in the window.

A scheduled prompt, a peer's or a plugin's turn, a task's notification and Lem's launch line as
a session's first prompt are none of his. A slash command is kept as he typed it, `/lem ARGS`
(`claude_talk.typed`). The output of a shell command or a local command that Claude Code puts
into a prompt of his (`<bash-stdout>`, `<local-command-stdout>`, read in the owner's transcripts
of 2026-12-07) is no words of his, and is left out.

The proof of his typed word on a command in his name reads the same turns of the session the
command runs in, whatever folder they name and at any moment (`own_turns`): the session is the
command's own, and the moment is the proof's to judge. What Lem wrote there about the session's
task, `claude_placed` reads.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_prompts, claude_talk
from lem.adapters.said_reach import Window
from lem.kernel.errors import Refusal
from lem.ports.said import Said

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping

    from lem.adapters.said_reach import Within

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
    said = heard_of(prompt, words, window)
    return said if said and within.holds(prompt.cwd) else None


def heard_of(prompt: claude_prompts.Prompt, words: str, window: Window) -> Said | None:
    """The entry of the prompt `prompt` with the words `words`, wherever its session ran, or
    None for one out of the window or with no words of his."""
    at = window.kept(prompt.timestamp)
    text, _ = claude_talk.typed(words)
    if at is None or not text or text.startswith(OUTPUTS):
        return None
    return Said(channel="typed", at=at, text=text, session=prompt.session)


def own_turns(environ: Mapping[str, str]) -> tuple[Said, ...]:
    """Each message the owner typed in the Claude Code session this command runs in
    (`claude_talk.own_transcript`), and each he sent while a turn ran, in order, read as
    `said_of` reads them, at any moment and in any folder: the proof of his typed word on a
    command in his name (`app/owner/word_typed.py`). Refused when the command runs in no
    session whose transcript Lem can read."""
    every = Window(since=None)
    heard = (
        heard_of(prompt, words, every)
        for prompt, words in persons(transcript_lines(environ))
    )
    return tuple(said for said in heard if said is not None)


def transcript_lines(environ: Mapping[str, str]) -> list[bytes]:
    """The lines of the transcript of the session this command runs in."""
    path = claude_talk.own_transcript(environ)
    try:
        return path.read_bytes().splitlines()
    except OSError as error:
        raise Refusal(
            "no-transcript",
            f"the transcript of this Claude Code session, {path}, does not read: {error}",
            "run this from the Claude Code session where the owner typed his words",
        ) from error
