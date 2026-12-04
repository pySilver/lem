"""The choices of a question block (`plannotator inbox --help`, "Asking the reviewer questions"
and "Decision lines and picture choices", 0.29.17).

A choice is `- [ ] LABEL`, `- [x] LABEL`, or a plain `- LABEL — ![ALT](PATH)` bullet of a picture
choice, at the block's own indent; its label runs to the first separator the Inbox cuts a label
at (` — `, ` – `, ` - `), and the rest is its description, as is a line indented under it.
"""

import re

from msgspec.structs import replace

from lem.records.base import Frozen

CHOICE = re.compile(r"[-*] \[[ xX]\] (?P<text>.+)")
PICTURE_CHOICE = re.compile(r"[-*] (?P<text>[^\[].*?\S\s+[—–-]\s+!\[.*)")
# The separators at which the Inbox cuts a choice's label from its description: ` — ` and
# ` - ` in `plannotator inbox --help`, and ` – ` by the count of the installed parser that
# `app/asking/picture.py` of Lem 0.4.19 cited.
SEPARATORS = (" — ", " – ", " - ")
DASHES = " —–-"


class Choice(Frozen, frozen=True, kw_only=True):
    """One choice: its label, and whether it says more than its label (a description, a
    picture, or a line under it)."""

    label: str
    described: bool


def choice_of(text: str) -> Choice:
    """The choice `text` names: its label, cut at the first separator."""
    cuts = [text.find(one) for one in SEPARATORS if one in text]
    if not cuts:
        return Choice(label=text.strip(), described="![" in text)
    cut = min(cuts)
    rest = text[cut:].strip(DASHES)
    return Choice(label=text[:cut].strip(), described=bool(rest))


def choice_line(line: str) -> Choice | None:
    """The choice a line at the block's own indent opens, or None."""
    found = CHOICE.fullmatch(line) or PICTURE_CHOICE.fullmatch(line)
    return None if found is None else choice_of(found["text"])


def under(line: str) -> bool:
    """Whether `line` is words indented under the line before it."""
    indented = line[:1].isspace()
    return indented and bool(line.strip())


def choices_of(lines: tuple[str, ...]) -> tuple[Choice, ...]:
    """The block's choices, each described when a line is indented under it."""
    found: list[Choice] = []
    for line in lines:
        opened = choice_line(line)
        if opened is not None:
            found.append(opened)
        elif found and under(line):
            last = found.pop()
            found.append(replace(last, described=True))
    return tuple(found)
