"""The blocks of a repair's list of places in one commit message
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, rule C and decision 2).

The builder that repairs a must-fix, on either track or at the owner's repair at the merge,
writes one block for each rule it repaired in the message of each commit that fixes a place of
that rule (`prompts/landing-findings.md`, `prompts/landing-gap.md`):

    repair of: review M | the owner's repair at the merge
    rule: THE RULE IN ONE SENTENCE
    search: THE COMMAND OR THE WORDS SEARCHED
    - PATH:SYMBOL: fixed | keeps it

A block opens at a line `repair of:` and ends at a blank line or at the next `repair of:`, so a
trailer after a blank line is no part of it. A block that does not read in this form keeps its
lines and says so (`in_form`), and is never left out: the next review round checks it by its
text (`prompts/review.md`, step 5). The review's inputs and the pull request take each block of
the range's commits, with its commit (`propose_seen.repairs`).
"""

from lem.records.base import Frozen, Sha

OPENING = "repair of:"
RULE = "rule:"
SEARCH = "search:"
# The opening of a place's line, and what the repair did there, its last words after `: `.
BULLET = "- "
STATES = frozenset(("fixed", "keeps it"))
APART = ": "
# The lines of the form before the first place: the opening, the rule and the search.
KEYS = (OPENING, RULE, SEARCH)
HEAD = len(KEYS)


class Place(Frozen, frozen=True, kw_only=True):
    """One place of a rule, as `PATH:SYMBOL`, and what the repair did there: `fixed`, or
    `keeps it` for a place it found to keep the rule already."""

    where: str
    state: str


class Repair(Frozen, frozen=True, kw_only=True):
    """One block of a repair's list: the review it repairs (`of`), the rule, the search and
    each place, as read; its lines as written (`text`); whether it reads in the form; and the
    commit whose message holds it, None until its reader sets it."""

    of: str
    rule: str = ""
    search: str = ""
    places: tuple[Place, ...] = ()
    text: str
    in_form: bool
    commit: Sha | None = None


def blocks(message: str) -> tuple[Repair, ...]:
    """Each block of a repair's list in `message`, in its order; none when it holds none."""
    paragraphs = message.replace("\r\n", "\n").split("\n\n")
    return tuple(read(lines) for found in paragraphs for lines in parted(found))


def parted(paragraph: str) -> tuple[tuple[str, ...], ...]:
    """The blocks of one paragraph, each from a line `repair of:` to the next or to the
    paragraph's end, with no line end; the lines before the first opening are none of them."""
    found: list[list[str]] = []
    for line in paragraph.split("\n"):
        if opens(line):
            found.append([])
        if found:
            found[-1].append(line.rstrip())
    return tuple(map(tuple, found))


def opens(line: str) -> bool:
    """Whether `line` opens a block."""
    return line.lstrip().startswith(OPENING)


def valued(line: str, key: str) -> str | None:
    """The words after `key` on `line`, or None when the line is not that key's."""
    bare = line.strip()
    if not bare.startswith(key):
        return None
    return bare.removeprefix(key).strip()


def first(lines: tuple[str, ...], key: str) -> str:
    """The words of the first line of `key` in `lines`, empty when none is there."""
    found = (valued(line, key) for line in lines)
    return next((words for words in found if words is not None), "")


def place_of(line: str) -> Place | None:
    """The place one line names, or None when the line is not a place in the form."""
    bare = line.strip()
    if not bare.startswith(BULLET):
        return None
    where, _, state = bare.removeprefix(BULLET).rpartition(APART)
    if not where.strip() or state not in STATES:
        return None
    return Place(where=where.strip(), state=state)


def heads_of(lines: tuple[str, ...]) -> tuple[str | None, ...]:
    """The words of the opening, the rule and the search, each from its own line in that
    order, None where that line is not its key's."""
    head = lines[:HEAD]
    keys = KEYS[: len(head)]
    return tuple(map(valued, head, keys, strict=True))


def in_form(lines: tuple[str, ...]) -> bool:
    """Whether a block reads in the form: its opening, its rule and its search each have
    words, in that order, and each line after them is a place, one at least."""
    words, rest = heads_of(lines), lines[HEAD:]
    placed = [place_of(line) is not None for line in rest]
    heads = len(words) == HEAD and all(words)
    return heads and bool(placed) and all(placed)


def read(lines: tuple[str, ...]) -> Repair:
    """One block, as read: each part found in it, and whether it reads in the form."""
    places = (place_of(line) for line in lines)
    return Repair(
        of=first(lines[:1], OPENING),
        rule=first(lines, RULE),
        search=first(lines, SEARCH),
        places=tuple(found for found in places if found is not None),
        text="\n".join(lines),
        in_form=in_form(lines),
    )
