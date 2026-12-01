"""The lines of a card's question block in the owner's Inbox, beside its question
(`cards.py`): whether the task goes on while it waits, in plain words and in the Inbox's own
lines (`Stakes:`, `Stopped:`, `Holds up:`), each option as a choice with its gray line, and the
recommended option with why (`Recommended:`, `Why:`), as `plannotator inbox --help` gives them
("Only in the Inbox", "Decision lines and picture choices", read 2026-12-01)."""

from typing import TYPE_CHECKING

from lem.model.owner import after_yes

if TYPE_CHECKING:
    from lem.app.asking.shape import Option, Prompt

SINGLE = "single"


def taken(prompt: Prompt) -> list[str]:
    """Each piece of the page that the block puts on a line: the prompt, what waits, and each
    option's label, gray line and reason."""
    lines = [prompt.prompt, *prompt.holds]
    lines.extend(one for one in (prompt.stopped, prompt.stakes) if one)
    for option in prompt.options:
        said = (option.label, option.subtitle, option.why)
        lines.extend(one for one in said if one)
    return lines


def waits(prompt: Prompt) -> list[str]:
    """Whether the task goes on, in plain words, then the Inbox's own lines of it: what the
    choice affects, why the task cannot go on, and the work that waits."""
    line = after_yes.meanwhile(prompt.stopped, prompt.holds)
    said = [f"{line}."] if line else []
    if prompt.stakes:
        said.append(f"Stakes: {prompt.stakes}")
    if prompt.stopped:
        said.append(f"Stopped: {prompt.stopped}")
    if prompt.holds:
        named = "; ".join(prompt.holds)
        said.append(f"Holds up: {named}")
    return said


def recommended(prompt: Prompt) -> list[str]:
    """The option the session recommends and why, for a choice of one with one such
    option."""
    marked = [one for one in prompt.options if one.recommended]
    if prompt.mode != SINGLE or len(marked) != 1:
        return []
    said = [f"Recommended: {marked[0].label}"]
    if marked[0].why:
        said.append(f"Why: {marked[0].why}")
    return said


def choices(options: tuple[Option, ...]) -> str:
    """The choices, one line each."""
    return "\n".join(choice(option) for option in options)


def choice(option: Option) -> str:
    """One choice, with the option's gray line."""
    if option.subtitle:
        return f"- [ ] {option.label} — {option.subtitle}"
    return f"- [ ] {option.label}"
