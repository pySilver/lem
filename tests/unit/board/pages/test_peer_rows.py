"""A joined computer's rows carry the time of its last answer, in the switcher and on the page of
every workspace, and say that they are from it once that answer is older than the time the peer
takes to answer again; the browser's clock moves the sign on from there."""

from datetime import timedelta

import msgspec

from fixtures.board import columns, frame
from fixtures.board.moments import NOW
from lem.addons.peers import look
from lem.addons.peers.rows import Row
from lem.board.inputs.page import Page
from lem.board.pages import observations, printing, render, spaces
from unit.board.pages.markup import Node, Parsed

HOST = "studio"
OWN = Row(name="shop", host=HOST, url=f"/{HOST}/shop/", waits=0, building=0, checks=0)


def ms_before(seconds: int) -> int:
    """The Unix milliseconds of `seconds` before NOW, as a peer's answer carries them."""
    return printing.milliseconds(NOW - timedelta(seconds=seconds))


FRESH = ms_before(3)
OLD = ms_before(125)
ROWS = (
    OWN,
    Row(
        name="lem",
        host="desk",
        url="/desk/lem/",
        waits=1,
        building=0,
        checks=0,
        answered=FRESH,
    ),
    Row(
        name="",
        host="attic",
        reachable=False,
        answered=OLD,
        said="no answer in time (ReadTimeout)",
    ),
)


def signs(root: Node) -> dict[str, Node]:
    """The sign of each row that has one, by the row's id."""
    rows = [*root.all(cls="ws-item"), *root.all(cls="workspace")]
    found = {}
    for row in rows:
        marked = [
            part for part in row.all(tag="small") if "data-answered" in part.attrs
        ]
        if marked:
            found[str(row.attrs["id"])] = marked[0]
    return found


def switcher_of(rows: tuple[Row, ...]) -> Node:
    menu = spaces.menu(rows, "shop", HOST, now=NOW)
    side = msgspec.structs.replace(frame.FRAME.sidebar, switcher=menu)
    view = msgspec.structs.replace(frame.FRAME, sidebar=side)
    page = render.section("page.html", Page(frame=view, tasks=columns.TASKS))
    return Parsed(page).root.one(id_="ws-switcher")


def index_of(rows: tuple[Row, ...]) -> Node:
    return Parsed(
        render.section("workspaces.html", spaces.index(rows, HOST, now=NOW))
    ).root


def test_each_peer_row_carries_its_last_answer_and_says_when_it_is_old() -> None:
    for root in (switcher_of(ROWS), index_of(ROWS)):
        found = signs(root)
        assert set(found) == {"/desk/lem/", "attic"}
        fresh, old = found["/desk/lem/"], found["attic"]
        assert fresh.attrs["data-answered"] == str(FRESH)
        assert old.attrs["data-answered"] == str(OLD)
        for sign in (fresh, old):
            assert sign.attrs["data-old-after"] == str(spaces.OLD_AFTER * 1000)
        assert "hidden" in fresh.attrs
        assert "hidden" not in old.attrs
        assert old.words() == "last answer 2m 05s ago"
        assert old.one(tag="span").attrs["data-ago"] == str(OLD)


def test_the_index_page_runs_the_browsers_clock_that_moves_the_sign() -> None:
    body = index_of(ROWS).one(tag="body")
    assert "clock" in str(body.attrs["data-controller"]).split()


def test_the_sign_shows_once_the_answer_is_older_than_the_interval() -> None:
    edge = spaces.OLD_AFTER
    at_edge = Row(name="lem", host="desk", url="/desk/lem/", answered=ms_before(edge))
    past_edge = msgspec.structs.replace(at_edge, answered=ms_before(edge + 1))
    shown = spaces.answer_of(at_edge, NOW)
    later = spaces.answer_of(past_edge, NOW)
    assert shown is not None and later is not None
    assert not shown.old
    assert later.old
    assert spaces.answer_of(OWN, NOW) is None


def test_a_computer_that_answers_each_look_never_shows_the_sign() -> None:
    assert (
        spaces.OLD_AFTER
        == look.LIST_FRESH + look.LIST_TIMEOUT + observations.TICK_SECONDS
    )


def test_a_reachable_peers_rows_carry_the_time_of_its_answer() -> None:
    peer = look.Peer("desk", 19037)
    peer.seen = look.Seen(
        reachable=True,
        rows=(Row(name="lem", host="desk", url="/desk/lem/"),),
        answered=FRESH,
        said="",
    )
    assert [row.answered for row in peer.shown()] == [FRESH]
    peer.failed("no answer in time (ReadTimeout)")
    assert [(row.answered, row.reachable) for row in peer.shown()] == [(FRESH, False)]


def test_the_switchers_count_says_where_something_waits_and_never_none() -> None:
    count = switcher_of(ROWS).one(tag="summary").one(tag="em")
    assert count.words() == "1"
    assert count.attrs["title"] == "In one other workspace something waits for you"
    two = (*ROWS, Row(name="blog", host=HOST, url=f"/{HOST}/blog/", waits=3))
    many = switcher_of(two).one(tag="summary").one(tag="em")
    assert many.attrs["title"] == "In 2 other workspaces something waits for you"
