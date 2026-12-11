"""A joined machine that does not answer, on the page at `/` and in the workspace menu
(`docs/plans/2026-12-10-unreachable-board-card-queue-count.md`, task 2; criteria 1, 2, 3 and 6,
decisions 5, 6 and 7): one plain line made from the machine's name and its last answer, never
from what the HTTP library said, over its last rows, dimmed with no counts; a machine that never
answered says so, with no rows.

Each case runs a real look of the peer (`Peer.refresh`) against an answer that fails, then draws
the page and the menu from what the peer shows, as the board does."""

import asyncio
from datetime import UTC, datetime, timedelta
from http import HTTPStatus
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest

from lem.addons.peers.look import Peer, Seen
from lem.board.counts import Row
from lem.board.pages import render, spaces
from unit.board.pages.markup import Parsed

if TYPE_CHECKING:
    from collections.abc import Callable

    from unit.board.pages.markup import Node

HOST = "macbook-pro"
DOWN = "silvers-mac-mini"
PORT = 4537
NOW = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
LAST = int((NOW - timedelta(hours=34)).timestamp() * 1000)
SILENT = f"{DOWN} does not answer · last answer 34h 00m ago"
NEVER = f"{DOWN} has not answered yet"
LEM = Row(
    name="lem",
    path="/Users/demo/Projects/lem",
    host=HOST,
    url=f"/{HOST}/lem/",
    waits=16,
    building=7,
    checks=0,
    running=7,
)
TRIAL = Row(
    name="two-mac-trial",
    path="/private/tmp/lem-two-mac/two-mac-trial",
    host=DOWN,
    url=f"/{DOWN}/two-mac-trial/",
    waits=0,
    building=1,
    checks=0,
    running=1,
)

type Answer = Callable[[httpx.Request], httpx.Response]


def bad_gateway(request: httpx.Request) -> httpx.Response:
    return httpx.Response(HTTPStatus.BAD_GATEWAY, request=request)


def timeout(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectTimeout("", request=request)


def refused(request: httpx.Request) -> httpx.Response:
    raise httpx.ConnectError("[Errno 61] Connection refused", request=request)


FAILURES = (bad_gateway, timeout, refused)


async def address(name: str, port: int) -> str:
    return f"https://{name}.example.ts.net:{port}"


def failed(answer: Answer, seen: Seen | None = None, own: Row = LEM) -> tuple[Row, ...]:
    """This board's row `own` and the rows the peer shows after a look that `answer` fails."""
    peer = Peer(DOWN, PORT, seen=seen or Seen())

    async def look() -> None:
        async with httpx.AsyncClient(transport=httpx.MockTransport(answer)) as client:
            await peer.refresh(address, client)

    asyncio.run(look())
    assert peer.seen.said, "the look did not fail"
    return (own, *peer.shown())


def answered_once(*rows: Row) -> Seen:
    return Seen(reachable=True, rows=rows, answered=LAST)


def page(rows: tuple[Row, ...]) -> str:
    return render.section("workspaces.html", spaces.index(rows, HOST, now=NOW))


def machine(html: str) -> Node:
    found = Parsed(html).root.all(tag="section")
    (section,) = (part for part in found if part.attrs.get("aria-label") == DOWN)
    return section


def menu(rows: tuple[Row, ...]) -> str:
    switch = spaces.menu(rows, LEM.name, HOST, now=NOW, joined=True)
    template = "{% import 'parts.html' as p %}{% include 'switcher.html' %}"
    return render.ENV.from_string(template).render(switch=switch, symbols={})


def item(html: str, id_: str) -> Node:
    return Parsed(html).root.one(id_=id_)


@pytest.mark.parametrize("answer", FAILURES, ids=lambda answer: answer.__name__)
def test_criterion_1_one_line_over_the_rows_dimmed_with_no_counts(
    answer: Answer,
) -> None:
    html = page(failed(answer, answered_once(TRIAL)))
    section = machine(html)
    lines = section.all(cls="machine-silent")
    assert [line.words() for line in lines] == [SILENT]
    row = section.one(tag="article")
    assert row.has("off")
    assert row.one(tag="b").words() == TRIAL.name
    assert row.one(tag="small").words() == TRIAL.path
    assert not row.all(tag="a")
    assert not row.all(cls="tag")


@pytest.mark.parametrize("answer", FAILURES, ids=lambda answer: answer.__name__)
def test_criterion_2_the_line_holds_no_text_of_the_http_library(answer: Answer) -> None:
    rows = failed(answer, answered_once(TRIAL))
    for html in (page(rows), menu(rows)):
        assert SILENT in Parsed(html).root.words()
        for said in (
            "Not reachable",
            "Server error",
            "502",
            "mozilla",
            "Connect",
            "Errno",
        ):
            assert said not in html


@pytest.mark.parametrize("answer", FAILURES, ids=lambda answer: answer.__name__)
def test_criterion_3_a_machine_that_never_answered_says_so_with_no_rows(
    answer: Answer,
) -> None:
    rows = failed(answer)
    html = page(rows)
    section = machine(html)
    assert [line.words() for line in section.all(cls="machine-silent")] == [NEVER]
    assert not section.all(tag="article")
    assert not section.all(cls="tag")
    for said in ("Not reachable", "Server error", "mozilla", "Errno"):
        assert said not in html


def test_decision_7_a_machine_that_answered_with_no_workspace_shows_the_line_alone() -> (
    None
):
    section = machine(page(failed(bad_gateway, answered_once())))
    assert [line.words() for line in section.all(cls="machine-silent")] == [SILENT]
    assert not section.all(tag="article")


def test_decision_2_the_browsers_clock_moves_the_age_of_the_last_answer() -> None:
    line = machine(page(failed(bad_gateway, answered_once(TRIAL)))).one(
        cls="machine-silent"
    )
    (age,) = (part for part in line.all(tag="span") if "data-ago" in part.attrs)
    assert age.attrs["data-ago"] == str(LAST)
    assert age.words() == "34h 00m ago"


def test_criterion_6_the_menu_says_the_line_for_a_workspace_of_a_machine_down() -> None:
    queued = msgspec.structs.replace(LEM, queued=2)
    html = menu(failed(bad_gateway, answered_once(TRIAL), own=queued))
    trial = item(html, TRIAL.url)
    assert trial.tag == "span" and trial.has("off")
    assert trial.one(cls="ws-c").words() == SILENT
    assert "Not reachable" not in html
    lem = item(html, LEM.url)
    assert lem.one(cls="ws-c").words() == (
        "16 wait for you · 7 building · 2 queued · 0 in checks and review"
    )


def test_decision_5_the_menu_gives_a_machine_that_never_answered_one_item_with_no_link() -> (
    None
):
    html = menu(failed(bad_gateway))
    items = Parsed(html).root.all(cls="ws-item")
    silent = [one for one in items if one.attrs.get("id") == DOWN]
    assert len(items) == 2 and len(silent) == 1
    (never,) = silent
    assert never.tag == "span"
    assert never.words() == NEVER


def test_decision_6_the_page_keeps_the_list_while_a_joined_machine_shows() -> None:
    lone = render.workspaces(spaces.index((LEM,), HOST, now=NOW))
    assert lone.status_code == HTTPStatus.FOUND
    assert lone.headers["location"] == LEM.url
    joined = render.workspaces(spaces.index(failed(bad_gateway), HOST, now=NOW))
    assert joined.status_code == HTTPStatus.OK
    assert NEVER in Parsed(bytes(joined.body).decode()).root.words()
