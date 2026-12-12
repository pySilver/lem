"""The choices of a question block (`plannotator inbox --help`, "Asking the reviewer questions"
and "Decision lines and picture choices", 0.29.17).

A choice is `- [ ] LABEL`, `- [x] LABEL`, or a plain `- LABEL — ![ALT](PATH)` bullet of a picture
choice, at the block's own indent; its label runs to the first separator the Inbox cuts a label
at (` — `, ` – `, ` - `), and the rest is its description, as is a line indented under it. The
rest of its own line is kept apart (`said`), since a choice of a page carries its pro and its
cost there (`model/asks/checks.py`, `form_faults`), and so is whether it is a `- [ ]` choice
(`boxed`).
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
    """One choice: its label, whether it says more than its label (a description, a picture,
    or a line under it), the text of its own line after its label and the separator, and
    whether it is a `- [ ]` choice rather than a plain bullet of a picture."""

    label: str
    described: bool
    said: str = ""
    boxed: bool = False


def choice_of(text: str, *, boxed: bool = False) -> Choice:
    """The choice `text` names: its label, cut at the first separator, and the rest of its
    line; a `- [ ]` choice when `boxed`."""
    cuts = [text.find(one) for one in SEPARATORS if one in text]
    if not cuts:
        return Choice(label=text.strip(), described="![" in text, boxed=boxed)
    cut = min(cuts)
    rest = text[cut:].strip(DASHES)
    label = text[:cut].strip()
    return Choice(label=label, described=bool(rest), said=rest, boxed=boxed)


def choice_line(line: str) -> Choice | None:
    """The choice a line at the block's own indent opens, or None."""
    boxed = CHOICE.fullmatch(line)
    found = boxed or PICTURE_CHOICE.fullmatch(line)
    if found is None:
        return None
    return choice_of(found["text"], boxed=boxed is not None)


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
