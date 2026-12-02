"""The lines that both forms of a card's question block in the owner's Inbox share
(`cards.py`, `picture.py`): each option as a choice with its gray line, and the option the
session recommends (`Recommended:`), as `plannotator inbox --help` gives them ("Asking the
reviewer questions", read 2026-12-01)."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.app.asking.shape import Option, Prompt

SINGLE = "single"


def recommended(prompt: Prompt) -> Option | None:
    """The option the session recommends, for a choice of one with one such option."""
    marked = [one for one in prompt.options if one.recommended]
    if prompt.mode != SINGLE or len(marked) != 1:
        return None
    return marked[0]


def choices(options: tuple[Option, ...]) -> str:
    """The choices, one line each."""
    return "\n".join(choice(option) for option in options)


def choice(option: Option) -> str:
    """One choice, with the option's gray line."""
    if option.subtitle:
        return f"- [ ] {option.label} — {option.subtitle}"
    return f"- [ ] {option.label}"
