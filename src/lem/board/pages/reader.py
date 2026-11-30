"""Where each push part of a board page lies in its HTML: an element marked `data-part`, by its
id, from its start tag to its end tag, the part around it, and the parts right inside it. An
element marked `data-turbo-permanent` lies there too, as a hole of its own: a morph never
changes it, so no comparison reads it. The templates put none inside a part: Turbo's stream
renderer puts a copy in place of a permanent element that a pushed part holds, and the original
leaves the page (`tests/unit/board/pages/test_permanent_outside_parts.py`).

The page is Lem's own template, so a part's end is the end tag of its own name that closes it:
the reader counts only the tags of that name inside it, and an element of another name left open
(a `<p>` or an `<li>`) does not move it.
"""

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

PART = "data-part"
PERMANENT = "data-turbo-permanent"
LINE = re.compile("\n")
# The elements that have no end tag, which a part's count of its own name never takes.
VOID = frozenset(
    (
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "source",
        "track",
        "wbr",
    )
)


class Unpushable(ValueError):
    """The page's parts do not read: a part with no id, two with one id, or one left open."""


@dataclass(frozen=True, slots=True)
class Hole:
    """A part or a permanent element inside another: its id, where it starts and ends in the
    page, and whether it is permanent."""

    id: str
    start: int
    end: int
    kept: bool


@dataclass(frozen=True, slots=True)
class Span:
    """A part as it lies in the page: its id, where it starts and ends, the id of the part
    around it, and the parts and permanent elements right inside it."""

    id: str
    start: int
    end: int
    within: str | None
    holes: tuple[Hole, ...]


# The spans of a page's parts, and the holes of the page outside every part.
type Read = tuple[tuple[Span, ...], tuple[Hole, ...]]


@dataclass(slots=True)
class Open:
    """A part or a permanent element whose end tag has not come yet."""

    id: str
    tag: str
    start: int
    kept: bool
    depth: int = 0
    holes: list[Hole] = field(default_factory=list)

    def hole(self, end: int) -> Hole:
        """The element's place in the one around it, now that it ends at `end`."""
        return Hole(id=self.id, start=self.start, end=end, kept=self.kept)


class Reader(HTMLParser):
    """The spans of a page's parts, in the order of their start tags, and the holes of the page
    outside every part."""

    def __init__(self, page: str) -> None:
        super().__init__(convert_charrefs=False)
        self.page = page
        ends = (found.end() for found in LINE.finditer(page))
        self.lines = [0, *ends]
        self.opened: list[Open] = []
        self.spans: list[Span] = []
        self.outside: list[Hole] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Count the tag in each open element of its name, and open it when it is marked."""
        if tag in VOID:
            self.marked(tag, dict(attrs), void=True)
            return
        for each in self.opened:
            if each.tag == tag:
                each.depth += 1
        self.marked(tag, dict(attrs), void=False)

    def handle_endtag(self, tag: str) -> None:
        """Close the innermost open element of the tag's name when the tag is its own."""
        named = [each for each in self.opened if each.tag == tag]
        if not named:
            return
        for each in named:
            each.depth -= 1
        if named[-1].depth < 0:
            closing = named[-1]
            self.opened.remove(closing)
            ended = self.page.index(">", self.at())
            self.closed(closing, ended + 1)

    def marked(self, tag: str, attrs: dict[str, str | None], *, void: bool) -> None:
        """Open a part or a permanent element, which a void one closes at once."""
        kept = PERMANENT in attrs
        if PART not in attrs and not kept:
            return
        name = attrs.get("id")
        if not name:
            raise Unpushable(f"a <{tag}> marked as a part has no id")
        start = self.at()
        found = Open(id=name, tag=tag, start=start, kept=kept)
        if void:
            text = self.get_starttag_text() or ""
            self.closed(found, start + len(text))
        else:
            self.opened.append(found)

    def closed(self, found: Open, end: int) -> None:
        """Keep the element's place in the one around it, and its span when it is a part."""
        hole = found.hole(end)
        around = self.around()
        holder = around.holes if around else self.outside
        if not any(each.kept for each in self.opened):
            holder.append(hole)
        if found.kept or any(each.kept for each in self.opened):
            return
        self.spans.append(
            Span(
                id=found.id,
                start=found.start,
                end=end,
                within=around.id if around else None,
                holes=tuple(found.holes),
            )
        )

    def around(self) -> Open | None:
        """The innermost open part, around the element being read."""
        parts = [each for each in self.opened if not each.kept]
        return parts[-1] if parts else None

    def at(self) -> int:
        """Where the tag being read starts in the page."""
        line, column = self.getpos()
        return self.lines[line - 1] + column


def spans_of(page: str) -> Read:
    """The spans of the page's parts in the order of their start tags, and the holes outside
    every part."""
    reader = Reader(page)
    reader.feed(page)
    reader.close()
    if reader.opened:
        last = reader.opened[-1].id
        raise Unpushable(f"the part {last} has no end tag")
    ordered = sorted(reader.spans, key=lambda span: span.start)
    names = [span.id for span in ordered]
    if len(set(names)) != len(names):
        raise Unpushable("two parts of the page have one id")
    return tuple(ordered), tuple(reader.outside)
