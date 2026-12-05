"""The parts of a merge message as its text: each Before and After pair in the Inbox's own form
for it, which the card draws side by side and stacks on a phone (`plannotator inbox --help
before-after`, "Pictures and clips, with words": a `Where:` line, then `Before:` and `After:`,
the three lines repeated for each place), then the other pictures one to a paragraph; each file it
attaches named in one line; and a `Missing:` line with why for each part that does not go, in
that part's place.

A picture is `![ALT](PATH)` by its absolute path, percent-encoded, which the Inbox decodes
(`pathCandidates` of Plannotator 0.29.18), so a space or a parenthesis of a path does not end
the link.
"""

from typing import TYPE_CHECKING
from urllib.parse import quote

if TYPE_CHECKING:
    from lem.addons.inbox.parts import Attached, Pair, Part, Pictures

# What an alt text leaves out: the brackets that would end it, and a line's end.
UNSAID = str.maketrans({"[": "", "]": "", "\n": " ", "\r": " "})
NEW = "Before: none"


def places(shown: Pictures) -> str:
    """The lines of every pair, for inside the question block, or "" with none."""
    return "\n".join(line for one in shown.pairs for line in place(one))


def place(pair: Pair) -> tuple[str, ...]:
    """One pair's `Where:`, `Before:` and `After:` lines; a side that does not go is its
    `Missing:` line, and a pair with no before is a view that is new."""
    before = NEW if pair.before is None else side("Before", pair.before)
    return (f"Where: {pair.name}", before, side("After", pair.after))


def side(label: str, part: Part) -> str:
    """One side of a pair: its picture, or why it is missing."""
    shown = image(part)
    return f"{label}: {shown}" if part.path else shown


def under(shown: Pictures) -> tuple[str, ...]:
    """The other pictures, each a paragraph of its own: its picture, or why it is missing."""
    return tuple(image(part) for part in shown.others)


def image(part: Part) -> str:
    """The picture `part` in the text, or its `Missing:` line."""
    if part.path is None:
        return missing(part.name, part.why or "")
    alt = part.name.removeprefix("media/").translate(UNSAID)
    return f"![{alt}]({quote(part.path, safe='/')})"


def named(one: Attached) -> str:
    """The line above the question that names a file the message attaches, or why it does not
    go."""
    part = one.part
    what = f"{one.what}, `{part.name}`"
    if part.path is None:
        return missing(what, part.why or "")
    return f"Attached: {what}."


def missing(what: str, why: str) -> str:
    """One part that does not go, with why: the question goes all the same."""
    said = why.rstrip(".")
    return f"Missing: {what}, because {said}."
