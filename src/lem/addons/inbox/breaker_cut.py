"""The breaker's document cut into its parts for its Inbox message (`breaker_parts.py`): at each
`## ` heading outside a code fence, as the check of its parts reads it
(`model/decisions/document.py`). The text before the first such heading (its `# ` title, the
callout and the outcome in two sentences) is one part, titled with the title's words, which leave
its lines; each other part keeps its heading's words as its title, and the part of the template it
is (`model/decisions/parts.py`), none for a heading the template does not name.
"""

from itertools import pairwise

from lem.model.criteria import fences
from lem.model.decisions import document
from lem.records.base import Frozen

# The title of the text before the first `## ` heading, when the document has no `# ` title.
UNTITLED = "The breaker"


class Part(Frozen, frozen=True, kw_only=True):
    """One part of the document: the words of its heading, the part of the template it is
    (None for the text before the first heading, or a heading the template does not name), its
    `## ` line as written (None for the text before the first heading), and its other lines."""

    title: str
    named: str | None = None
    heading: str | None = None
    body: tuple[str, ...] = ()


def code_lines(rows: list[str]) -> frozenset[int]:
    """The numbers of the lines inside a code fence, its marks too; a fence that never closes
    runs to the end of the document, as Lem reads it everywhere else."""
    code: set[int] = set()
    for fence in fences.fences(rows):
        code.update(range(fence.first, fence.last + 1))
    return frozenset(code)


def headed(piece: list[str]) -> Part:
    """The part that the `## ` line first in `piece` opens, with the lines under it."""
    heading, *body = piece
    title = " ".join(heading.removeprefix(document.H2).split())
    named = document.part_named(heading)
    return Part(title=title, named=named, heading=heading, body=tuple(body))


def titled(lead: list[str], title: str) -> Part:
    """The text before the first heading, titled `title`, the document's `# ` line, which
    leaves its lines; titled `UNTITLED` when the document has none."""
    if not title:
        return Part(title=UNTITLED, body=tuple(lead))
    body = list(lead)
    marked = [row for row in body if row.startswith(document.H1)]
    if marked:
        body.remove(marked[0])
    return Part(title=title, body=tuple(body))


def starts_of(rows: list[str], code: frozenset[int]) -> list[int]:
    """The numbers of the `## ` lines of `rows` outside a code fence."""
    numbered = enumerate(rows)
    heads = [index for index, row in numbered if row.startswith(document.H2)]
    return [index for index in heads if index not in code]


def pieces_of(rows: list[str], code: frozenset[int]) -> list[list[str]]:
    """The lines of `rows` cut before each `## ` line outside a code fence: the lines before
    the first such line, then the lines of each part."""
    bounds = pairwise((0, *starts_of(rows, code), len(rows)))
    return [rows[start:end] for start, end in bounds]


def parts_of(text: str) -> tuple[Part, ...]:
    """The parts of the document `text`, in its order: the text before the first `## `
    heading, when it holds any, then each part a `## ` heading opens."""
    rows = text.splitlines()
    code = code_lines(rows)
    pieces = pieces_of(rows, code)
    lead = titled(pieces[0], document.title_line(rows, code))
    rest = tuple(map(headed, pieces[1:]))
    return (lead, *rest) if "".join(lead.body).strip() else rest
