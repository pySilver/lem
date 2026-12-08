"""The `Turns` port on Claude Code: who wrote one prompt of a session, by its transcript
(`claude_prompts`), which the correction worker asks before anything is sent.

The prompt is the one whose `promptId` is the hook's `prompt_id`. With no id it is found by its
words, and only as the transcript's newest prompt: an older prompt with the same words is no
proof of this one's origin (a launch line the owner types again later would meet the session's
first prompt by its words and be dropped), so while the newest prompt is another one, this one
is not seen yet. A transcript that does not read, or does not show the prompt, says `unseen`.
"""

from typing import TYPE_CHECKING

from lem.adapters import claude_prompts

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from lem.ports.harness import Origin


class ClaudeTurns:
    """Who wrote a prompt of a Claude Code session."""

    def origin(self, transcript: Path, prompt_id: str | None, words: str) -> Origin:
        """The origin of the prompt `prompt_id`, or with none of the newest prompt when its
        words are `words`; `unseen` when the transcript does not show it or does not read."""
        try:
            with transcript.open("rb") as lines:
                return origin_in(lines, prompt_id, words.strip())
        except OSError:
            return "unseen"


def origin_in(lines: Iterable[bytes], prompt_id: str | None, words: str) -> Origin:
    """The origin of the prompt in the transcript's `lines`, as `ClaudeTurns.origin` says."""
    first: claude_prompts.Prompt | None = None
    newest: tuple[claude_prompts.Prompt, str] | None = None
    for prompt, said in claude_prompts.opening(lines):
        if first is None and not prompt.meta:
            first = prompt
        if prompt_id and prompt.prompt_id == prompt_id:
            return verdict(prompt, said, first=prompt is first)
        newest = (prompt, said)
    if prompt_id or newest is None:
        return "unseen"
    return by_words(newest, words, first)


def by_words(
    newest: tuple[claude_prompts.Prompt, str],
    words: str,
    first: claude_prompts.Prompt | None,
) -> Origin:
    """The origin of the newest prompt when its words are `words`; `unseen` else."""
    prompt, said = newest
    if said.strip() != words:
        return "unseen"
    return verdict(prompt, said, first=prompt is first)


def verdict(prompt: claude_prompts.Prompt, words: str, *, first: bool) -> Origin:
    """A person's prompt, or the machinery's."""
    return (
        "person" if claude_prompts.by_person(prompt, words, first=first) else "machine"
    )
