"""The comparison of a page's push parts (`board/pages/parts.py`, `reader.py`): a part's own text
holds each part inside it as a mark, so a change inside one part sends that part alone; a part
that appears or goes sends the part around it whole; the clock's words and a permanent element
are no change; and a page whose parts do not read, or that changed outside every part, takes
the refresh."""

import pytest

from lem.board.pages import parts, reader

PAGE = """<html><head><title id="title" data-part>{title}</title></head><body>
<div class="shell"><div id="col-a" data-part><div class="head"><div>{count}</div></div>
{cards}
</div><div id="col-b" data-part><p>open paragraph
<li>open item</div>
<span id="live" data-turbo-permanent data-stream-since-value="{version}"><b id="inside" data-part>x</b></span>
<input id="query" data-turbo-permanent value="{version}">
<span id="clock" data-part><span data-ago="{at}">{ago}</span></span>
</div></body></html>"""
CARD = '<article id="card-{name}" data-part><div><div>{words}</div></div></article>'


def page(
    cards: tuple[tuple[str, str], ...] = (("one", "first"), ("two", "second")),
    **fields: str,
) -> parts.Drawn:
    shown = {
        "title": "Tasks",
        "count": "2",
        "version": "v1",
        "at": "1000",
        "ago": "1m ago",
        **fields,
    }
    drawn_cards = "".join(CARD.format(name=name, words=words) for name, words in cards)
    return parts.drawn(PAGE.format(cards=drawn_cards, **shown))


def ids(sent: parts.Drawn, now: parts.Drawn) -> list[str]:
    going = parts.pushed(sent, now)
    assert going is not None
    return [part.id for part in going]


def test_each_part_reads_from_its_start_tag_to_the_end_tag_that_closes_it() -> None:
    found = page().parts
    assert list(found) == ["title", "col-a", "card-one", "card-two", "col-b", "clock"]
    assert found["card-one"].html == CARD.format(name="one", words="first")
    assert found["card-one"].within == "col-a"
    assert found["col-b"].html.endswith("<li>open item</div>")
    assert found["col-a"].own.count("<part card-") == 2
    assert "first" not in found["col-a"].own


def test_a_change_inside_one_card_sends_that_card_alone() -> None:
    changed = (("one", "first"), ("two", "changed"))
    assert ids(page(), page(changed)) == ["card-two"]


def test_a_card_that_goes_or_moves_sends_the_part_around_it_whole() -> None:
    assert ids(page(), page((("one", "first"),))) == ["col-a"]
    assert ids(page(), page((("two", "second"), ("one", "first")))) == ["col-a"]
    going = parts.pushed(page(), page((("one", "first"), ("three", "new"))))
    assert going is not None
    [around] = going
    assert 'id="card-three"' in around.html


def test_the_clocks_words_and_a_permanent_element_are_no_change() -> None:
    assert ids(page(), page(ago="2m ago", version="v2")) == []
    assert ids(page(), page(at="2000")) == ["clock"]
    assert "inside" not in page().parts
    assert ids(page(), page(title="Tasks · 3 build")) == ["title"]


def test_a_change_outside_every_part_takes_the_refresh() -> None:
    sent = page()
    now = parts.drawn(parts_page().replace('class="shell"', 'class="shell railed"'))
    assert parts.pushed(sent, now) is None
    assert parts.change(sent, now) == parts.REFRESH
    assert parts.change(None, sent) == parts.REFRESH
    assert parts.change(sent, None) == parts.REFRESH


def parts_page() -> str:
    cards = "".join(
        CARD.format(name=name, words=words)
        for name, words in (("one", "first"), ("two", "second"))
    )
    return PAGE.format(
        cards=cards, title="Tasks", count="2", version="v1", at="1000", ago="1m ago"
    )


def test_the_change_is_one_morph_replace_for_each_part_in_the_pages_order() -> None:
    sent = page()
    now = page((("one", "new"), ("two", "newer")))
    assert parts.change(sent, now) == (
        '<turbo-stream action="replace" method="morph" target="card-one">'
        f"<template>{CARD.format(name='one', words='new')}</template></turbo-stream>"
        '<turbo-stream action="replace" method="morph" target="card-two">'
        f"<template>{CARD.format(name='two', words='newer')}</template></turbo-stream>"
    )
    assert parts.change(sent, sent) == ""


@pytest.mark.parametrize(
    "broken",
    [
        '<div data-part id="a"></div><div data-part id="a"></div>',
        "<div data-part></div>",
        '<div data-part id="a"><div></div>',
    ],
    ids=["two parts with one id", "a part with no id", "a part left open"],
)
def test_parts_that_do_not_read_are_unpushable(broken: str) -> None:
    with pytest.raises(reader.Unpushable):
        parts.drawn(broken)
