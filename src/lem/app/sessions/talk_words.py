"""The words of a turn as `lem session talk` matches, names and dates them."""

from functools import partial
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.adapters.claude_talk import Turn

# How many words of a turn name it.
FIRST_WORDS = 8
# A moment's text to its minute.
MINUTE = 16
# The quotation marks a loose lookup leaves out: straight double and single quotes and backticks,
# which a shell takes away or reads as a command, and curly quotes and guillemets beside them.
QUOTES = str.maketrans("", "", "\"'`\u201c\u201d\u2018\u2019\u00ab\u00bb\u2039\u203a")


def flat(text: str) -> str:
    """The words of `text` with one space between each."""
    return " ".join(text.split())


def loose(text: str) -> str:
    """The words of `text` with its quotation marks left out."""
    return flat(text.translate(QUOTES))


def typed(turns: tuple[Turn, ...], words: str) -> str | None:
    """The newest owner turn's first words, as it has them, that `words` start once quotation
    marks are left out of both; None when no turn's do. The run is a prefix of the turn, so
    `starts` takes it exactly."""
    wanted = loose(words)
    if not wanted:
        return None
    match = partial(begins, wanted=wanted)
    found = next(filter(match, owner_said(turns)), None)
    return shortest(found, wanted) if found else None


def owner_said(turns: tuple[Turn, ...]) -> Iterator[str]:
    """The text and the slash command's arguments of each owner turn, the newest first."""
    for turn in reversed(turns):
        if turn.who == "owner":
            yield flat(turn.text)
            yield flat(turn.args or "")


def begins(said: str, wanted: str) -> bool:
    """Whether `wanted` starts `said` once its quotation marks are left out."""
    return loose(said).startswith(wanted)


def shortest(said: str, wanted: str) -> str:
    """The fewest first words of `said` that `wanted` starts once quotation marks are left
    out."""
    words = said.split(" ")
    counts = range(1, len(words) + 1)
    runs = (" ".join(words[:count]) for count in counts)
    match = partial(begins, wanted=wanted)
    return next(filter(match, runs), said)


def starts(turn: Turn, words: str) -> bool:
    """Whether an owner turn starts with `words`, or its slash command's arguments do."""
    wanted = flat(words)
    said = (flat(turn.text), flat(turn.args or ""))
    owner = turn.who == "owner"
    return owner and any(one.startswith(wanted) for one in said)


def words_of(text: str) -> str:
    """The first words of a turn, with an ellipsis when it has more."""
    words = flat(text).split(" ")
    shown = " ".join(words[:FIRST_WORDS])
    return f"{shown} …" if len(words) > FIRST_WORDS else shown


def when(stamp: str | None) -> str:
    """The moment to the minute in UTC: `2026-11-19T14:17:34.495Z` as `2026-11-19 14:17 UTC`."""
    if not stamp or len(stamp) < MINUTE:
        return "an unknown time"
    minute = stamp[:MINUTE].replace("T", " ")
    return f"{minute} UTC"


def owner_turns(turns: tuple[Turn, ...], words: str) -> list[int]:
    """The places of the owner turns that `words` starts."""
    found = partial(starts, words=words)
    return [place for place, turn in enumerate(turns) if found(turn)]


def lem_said(turn: Turn) -> bool:
    """Whether the agent said the turn."""
    return turn.who == "lem"
