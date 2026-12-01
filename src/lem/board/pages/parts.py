"""The parts of a board page that its stream pushes, and which of them changed since the draw it
sent before (`docs/plans/2026-11-29-board-card-opens-at-once.md`, task 4).

A part is an element the page marks `data-part`, by its id: a card, a column's body, its tab and
its head, a row of "Waits for you", the open panel's frame, a version token, a row of the
switcher, and the larger places around them. A part's own text is its HTML with each part right
inside it as a mark of its id, so no part holds another: a card that changes sends that card
alone, and a column's body goes only when the set or the order of its cards changed. A part that
appears or goes changes the own text of the part around it, which then goes whole, with the parts
inside it. The text that the browser's clock moves on (`data-ago`, `data-since`) and the elements
a morph keeps (`data-turbo-permanent`) are no change. When the page outside every part changed,
the tab takes the page's own refresh.

No part holds a permanent element. Turbo renders a push with each permanent element it names
swapped for a clone of the page's, and the controller on that element starts again: the stream's
own element (`status.html`) in a part forgot the post it held at each push (2026-12-01).
`tests/unit/board/pages/test_permanent_outside_parts.py` holds this for every view.
"""

import html
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.board.pages import reader

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

REFRESH = '<turbo-stream action="refresh"></turbo-stream>'
# A moment the browser's clock prints again each second (`controllers/clock.js`), whose words
# at the draw's minute are no change.
TICKING = re.compile(r'(<[^<>]*\bdata-(?:ago|since)="[^"]*"[^<>]*>)[^<]*')


@dataclass(frozen=True, slots=True)
class Part:
    """One part of a page: its id, its HTML with the parts inside it, its own text, and the id
    of the part around it."""

    id: str
    html: str
    own: str
    within: str | None


@dataclass(frozen=True, slots=True)
class Drawn:
    """A page as its stream compares it: each part by its id, in the order of the page, and
    the page outside every part."""

    parts: Mapping[str, Part]
    rest: str


def drawn(page: str) -> Drawn:
    """The parts of the page's HTML; `reader.Unpushable` when they do not read."""
    spans, outside = reader.spans_of(page)
    parts = {
        span.id: Part(
            id=span.id,
            html=page[span.start : span.end],
            own=own(page, span.start, span.end, span.holes),
            within=span.within,
        )
        for span in spans
    }
    return Drawn(parts=parts, rest=own(page, 0, len(page), outside))


def own(page: str, start: int, end: int, holes: Iterable[reader.Hole]) -> str:
    """The text from `start` to `end`, each hole as a mark of its id, and the ticking moments
    with no words."""
    pieces: list[str] = []
    at = start
    for hole in holes:
        pieces.append(page[at : hole.start])
        pieces.append(f"<part {hole.id}>")
        at = hole.end
    pieces.append(page[at:end])
    return TICKING.sub(r"\1", "".join(pieces))


def pushed(sent: Drawn, now: Drawn) -> tuple[Part, ...] | None:
    """The parts of `now` whose own text is not the one `sent` had, or that `sent` lacked, each
    with the parts inside it, in the order of the page; None when the page outside every part
    changed."""
    if sent.rest != now.rest:
        return None
    going: list[Part] = []
    covered: set[str] = set()
    for part in now.parts.values():
        before = sent.parts.get(part.id)
        if part.within in covered:
            covered.add(part.id)
        elif before is None or before.own != part.own:
            going.append(part)
            covered.add(part.id)
    return tuple(going)


def change(sent: Drawn | None, now: Drawn | None) -> str:
    """What the stream sends a tab for its page `now` after `sent`: a Turbo Stream `replace`
    with `method="morph"` for each part that changed, the page's refresh when its parts do not
    compare, or nothing."""
    if sent is None or now is None:
        return REFRESH
    going = pushed(sent, now)
    if going is None:
        return REFRESH
    return "".join(
        f'<turbo-stream action="replace" method="morph" target="{html.escape(part.id)}">'
        f"<template>{part.html}</template></turbo-stream>"
        for part in going
    )
