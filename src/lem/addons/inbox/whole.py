"""What keeps a card's question one block in the owner's Inbox (`cards.sayable`): every fence of
the words above the block closed, so that none takes the block in, and each one-line field with
no line break of any kind, so that none adds a line of the block's own, a choice among them."""

import re

# A line that opens or closes a fenced block of Markdown: three backticks or tildes or more,
# indented three spaces at most, then its info string.
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def one_line(text: str) -> bool:
    """Whether `text` holds no line break: no line feed, no carriage return, and no other
    character that `str.splitlines` breaks at."""
    return not text or text.splitlines() == [text]


def closed(lines: list[str]) -> bool:
    """Whether every fenced block that the lines open, they close too."""
    opened: str | None = None
    for line in lines:
        found = FENCE.match(line)
        if found is not None:
            opened = fenced(opened, found[1], found[2])
    return opened is None


def fenced(opened: str | None, mark: str, rest: str) -> str | None:
    """The fence that is open after a fence line: a new one, the same, or none."""
    if opened is None:
        return None if mark.startswith("`") and "`" in rest else mark
    return None if closes(opened, mark, rest) else opened


def closes(opened: str, mark: str, rest: str) -> bool:
    """Whether a fence line closes the open fence: of its character, as long at least, and
    with nothing after it."""
    same = mark[0] == opened[0]
    return same and len(mark) >= len(opened) and not rest.strip()
