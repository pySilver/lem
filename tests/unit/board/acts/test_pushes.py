"""The stream sends each open tab only the parts of its page that changed (criterion 3 of
`docs/plans/2026-11-29-board-card-opens-at-once.md`, task 4): it draws the page of the address its
open names from the kept board, which is the first draw it sent, and at each change sends a Turbo
Stream `replace` with `method="morph"` for each part whose own text changed. A tab whose token is
old, or whose open says `since=`, takes one `refresh` first. A card in Building or in Checks and
review shows its branch's newest commit as a chip."""

import os
import re
from contextlib import aclosing
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from threading import Event
from typing import TYPE_CHECKING, cast

import anyio
import msgspec
import pytest
from msgspec.structs import replace
from starlette.requests import Request

from fakes.records import MOMENT
from lem.app.owner import forge
from lem.board import stream, workspaces
from lem.board.duties import forge_look
from lem.board.duties.memory import MEMORY
from lem.board.pages import address, parts, reader
from lem.kernel import clock
from lem.records.workspace import Row
from lem.store import tasks
from unit.board.acts.acts import SLUG, read
from unit.board.acts.test_kept_board import (
    BRANCH,
    a_workspace,
    app_of,
    boards_of,
    committed,
    path,
    space_of,
)

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Callable

    from sse_starlette import ServerSentEvent
    from starlette.requests import Request as Asked

    from fakes.git import ModelGit
    from lem.board.counts import Rows
    from unit.board.acts.conftest import Board

PEER = "desk"
# A joined computer's look interval, in milliseconds (`addons/peers/look.py`, `LIST_FRESH`).
LOOK_MS = 5000
OTHER = "add-a-flag"
OTHER_BRANCH = "feat/add-a-flag"
TARGET = re.compile(r'<turbo-stream action="replace" method="morph" target="([^"]+)">')


@pytest.fixture(autouse=True)
def still(monkeypatch: pytest.MonkeyPatch) -> None:
    """One moment for every draw, so that the status bar's read time is no change, and a
    quick poll of the stream."""
    monkeypatch.setattr(clock, "now", lambda: MOMENT + timedelta(hours=1))
    monkeypatch.setattr(stream, "TICK_SECONDS", 0.01)


def opened_at(board: Board, tail: str = "/") -> address.Address:
    """The page at `board.base + tail`, as the stream of that tab draws it."""
    scope = {
        "type": "http",
        "method": "GET",
        "path": f"{board.base}/stream",
        "root_path": "",
        "scheme": "http",
        "headers": [(b"host", b"127.0.0.1:4999")],
        "query_string": b"",
        "path_params": path(board),
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 4999),
        "app": app_of(board),
    }
    found = address.at(Request(scope), space_of(board), f"{board.base}{tail}")
    assert found is not None
    return found


def seen_of(page: address.Address, before: address.Seen | None = None) -> address.Seen:
    """The tab's page as a poll of its stream reads it, after `before`."""
    return anyio.run(anyio.to_thread.run_sync, page.seen, before)


def drawn(page: address.Address) -> parts.Drawn:
    seen = seen_of(page)
    assert seen.drawn is not None
    return seen.drawn


def pushed_ids(page: address.Address, change: object = None) -> list[str]:
    """The ids of the parts the stream sends after the case's change, in the page's order."""
    before = drawn(page)
    assert callable(change)
    change()
    going = parts.pushed(before, drawn(page))
    assert going is not None, "the page outside every part changed"
    return [part.id for part in going]


def test_a_commit_on_one_branch_pushes_that_card_alone(board: Board) -> None:
    git = a_workspace(board)
    page = opened_at(board)
    shown: list[str] = []

    def commit() -> None:
        shown.append(committed(git, OTHER_BRANCH, {"more.py": b"more\n"}))

    assert pushed_ids(page, commit) == ["stream-page", f"card-{OTHER}"]
    card = drawn(page).parts[f"card-{OTHER}"].html
    assert shown[0][:7] in card


def test_a_card_that_moves_to_another_column_sends_both_columns_bodies(
    board: Board,
) -> None:
    a_workspace(board)
    page = opened_at(board)

    def checks() -> None:
        before = read(board, OTHER)
        tasks.update(
            board.state,
            OTHER,
            lambda found: replace(found, task=replace(found.task, status="landing")),
            before.revision,
        )

    going = pushed_ids(page, checks)
    assert "col-body-build" in going
    assert "col-body-checks" in going
    assert f"card-{OTHER}" not in going
    assert "card-gift-note" not in going
    assert {"ktab-build", "ktab-checks", "col-head-build", "col-head-checks"} <= set(
        going
    )
    moved = drawn(page).parts["col-body-checks"].html
    assert f'id="card-{OTHER}"' in moved


def test_a_new_version_alone_pushes_only_its_token(board: Board) -> None:
    a_workspace(board)
    page = opened_at(board)
    local = board.checkout / ".lem" / "settings.local.toml"
    local.write_text("")

    def touched() -> None:
        later = local.stat().st_mtime + 60
        os.utime(local, (later, later))

    assert pushed_ids(page, touched) == ["stream-page"]


def test_the_open_panels_frame_goes_as_one_part(board: Board) -> None:
    git = a_workspace(board)
    page = opened_at(board, f"/tasks/{SLUG}")

    def commit() -> None:
        committed(git, BRANCH, {"later.py": b"later\n"})

    going = pushed_ids(page, commit)
    assert going == ["stream-page", f"card-{SLUG}", "task"]
    frame = drawn(page).parts["task"]
    assert frame.html.startswith('<turbo-frame id="task"')
    assert 'id="stream-panel"' in frame.html


@pytest.mark.parametrize("tail", ["/", "/backlog", f"/tasks/{SLUG}"])
def test_no_part_carries_a_permanent_element(board: Board, tail: str) -> None:
    """Turbo renders a push with each permanent element it names swapped for a clone of the
    page's, so the controller on that element starts again: the stream's forgot the post it
    held, and the refresh its new open took stopped the start of a task from the backlog
    (2026-12-01)."""
    a_workspace(board)
    found = drawn(opened_at(board, tail)).parts.values()
    assert [part.id for part in found if reader.PERMANENT in part.html] == []


def test_a_warning_that_comes_pushes_the_status_bar_and_no_refresh(
    board: Board,
) -> None:
    """A warning of the status bar comes as a push of its part: the page's refresh would start
    a visit that stops a post the owner sends in its 150 ms (Turbo's debounce)."""
    a_workspace(board)
    page = opened_at(board)

    def unreadable() -> None:
        (board.state / "tasks" / OTHER / "task.json").write_text("{")

    going = pushed_ids(page, unreadable)
    assert "status-read" in going
    assert 'class="bad"' in drawn(page).parts["status-read"].html


async def first(messages: AsyncGenerator[ServerSentEvent]) -> ServerSentEvent:
    with anyio.fail_after(5):
        return await anext(messages)


@dataclass
class Opening:
    """A tab's page whose stream says when its open drew the page, so that a case changes the
    workspace after the open and never before it."""

    page: address.Address
    drew: Event = field(default_factory=Event)

    def seen(self, before: address.Seen | None = None) -> address.Seen:
        found = self.page.seen(before)
        self.drew.set()
        return found


def after_the_open(
    page: address.Address, rendered: tuple[str, ...], change: Callable[[], object]
) -> ServerSentEvent:
    """The first message of the tab's stream, whose open names `rendered`, after `change`
    came once the open drew the page."""
    opening = Opening(page)
    got: list[ServerSentEvent] = []

    async def check() -> None:
        messages = stream.pushing(
            cast("address.Address", opening), rendered=rendered, missed=False
        )
        async with aclosing(messages), anyio.create_task_group() as group:

            async def take() -> None:
                got.append(await first(messages))

            group.start_soon(take)
            assert await anyio.to_thread.run_sync(opening.drew.wait, 5)
            change()

    anyio.run(check)
    return got[0]


def test_a_new_answer_of_a_joined_computer_that_is_up_pushes_its_row(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A joined computer answers each look with the same rows while nothing of this board
    changes: each answer reaches the tab, so its row never shows the sign of an old one."""
    a_workspace(board)
    now = clock.now()
    answered = [int(now.timestamp() * 1000) - LOOK_MS]

    def peers(request: Asked, own: Rows) -> Rows:
        row = Row(
            name="lem",
            host=PEER,
            url=f"/{PEER}/lem/",
            waits=0,
            building=0,
            checks=0,
            answered=answered[0],
        )
        return (*own, row)

    monkeypatch.setattr(app_of(board).state, "peer_spaces", peers)
    page = opened_at(board)
    before = seen_of(page)
    answered[0] += LOOK_MS
    after = seen_of(page, before)
    assert after is not before
    assert before.drawn is not None
    assert after.drawn is not None
    going = parts.pushed(before.drawn, after.drawn)
    assert going is not None, "the page outside every part changed"
    rows = [part for part in going if f'data-answered="{answered[0]}"' in part.html]
    assert len(rows) == 1, [part.id for part in going]
    assert PEER in rows[0].html


def test_a_commit_between_the_panels_draw_and_its_streams_open_takes_the_refresh(
    board: Board,
) -> None:
    """The panel was drawn at the branch's tip A; a builder commits B before the stream opens
    and before the watch's next tick, so the kept board's version is the same: the tip in the
    panel's token still tells the open that the tab shows an older commit."""
    git = a_workspace(board)
    boards_of(board).tick()
    page = opened_at(board, f"/tasks/{SLUG}")
    shown = seen_of(page).stamp
    committed(git, BRANCH, {"later.py": b"later\n"})
    rendered = (shown.version, shown.rendered)

    async def check() -> None:
        async with aclosing(
            stream.pushing(page, rendered=rendered, missed=False)
        ) as messages:
            message = await first(messages)
        assert message.data == stream.REFRESH

    anyio.run(check)


@pytest.mark.parametrize("written", ["forge.json", "inbox.json", "backlog"])
def test_a_file_written_between_the_pages_draw_and_its_streams_open_takes_the_refresh(
    board: Board, written: str
) -> None:
    """The page was drawn at the kept version; a file the draw reads itself (the server's
    look at GitHub, the Inbox, an item of the backlog) is written before the stream opens and
    before the watch's next tick, so the version is the same, and the open's draw reads the
    new file. The tab shows the old one, and no later push would send it, since each push
    compares with the open's draw: the open takes the refresh (the live sign stayed amber
    after a fresh look, 2026-12-01)."""
    a_workspace(board)
    boards_of(board).tick()
    page = opened_at(board)
    shown = seen_of(page).stamp
    if written == "backlog":
        item = board.checkout / "docs" / "backlog" / "a-late-item.md"
        item.parent.mkdir(parents=True, exist_ok=True)
        item.write_text("---\nworth: later\n---\n# A late item\n", encoding="utf-8")
    elif written == forge.LOOK:
        look = forge.Look(looked=clock.now())
        (board.state / forge.LOOK).write_bytes(msgspec.json.encode(look))
    else:
        (board.state / written).write_text("{}", encoding="utf-8")

    async def check() -> None:
        async with aclosing(
            stream.pushing(page, rendered=(shown.version,), missed=False)
        ) as messages:
            message = await first(messages)
        assert message.data == stream.REFRESH

    anyio.run(check)


def test_a_line_of_the_servers_memory_set_and_taken_away_between_two_ticks_goes_away(
    board: Board,
) -> None:
    """The server keeps a problem in memory after the tab's draw and before the watch's next
    tick: the open's draw shows it and the tab takes the refresh. The problem goes before that
    tick too, so no version ever moves: the stream draws again at its next poll, since its
    last draw was not settled, and pushes the status bar's facts with no problem (the live
    sign stayed red, 2026-12-01)."""
    a_workspace(board)
    boards_of(board).tick()
    page = opened_at(board)
    shown = seen_of(page).stamp
    kept = MEMORY.of(board.checkout)
    kept.problems[forge_look.PROBLEM] = "the board cannot ask GitHub"

    async def check() -> None:
        async with aclosing(
            stream.pushing(page, rendered=(shown.version,), missed=False)
        ) as messages:
            opened = await first(messages)
            kept.problems.pop(forge_look.PROBLEM, None)
            gone = await first(messages)
        assert opened.data == stream.REFRESH
        assert "status-facts" in TARGET.findall(str(gone.data))
        assert "the board cannot ask GitHub" not in str(gone.data)

    try:
        anyio.run(check)
    finally:
        kept.problems.pop(forge_look.PROBLEM, None)


def test_a_failed_loop_of_the_server_moves_the_version_and_pushes_the_status_bar(
    board: Board,
) -> None:
    """Every board's status bar shows a loop of the server whose last step failed, so the
    failure moves the board's version at the watch's next tick, and the stream pushes the
    status bar's facts; with no move, the tab would show the failure only at the next
    change of something else."""
    a_workspace(board)
    boards_of(board).tick()
    page = opened_at(board)
    before = seen_of(page)
    MEMORY.looped("the loop of the case", "the loop of the case failed")
    try:
        boards_of(board).tick()
        after = seen_of(page, before)
    finally:
        MEMORY.looped("the loop of the case", None)
    assert after.stamp != before.stamp
    assert before.drawn is not None
    assert after.drawn is not None
    going = parts.pushed(before.drawn, after.drawn)
    assert going is not None, "the page outside every part changed"
    facts = [part for part in going if part.id == "status-facts"]
    assert len(facts) == 1
    assert "the loop of the case failed" in facts[0].html


def test_the_first_sent_is_the_draw_of_the_opens_address(board: Board) -> None:
    git = a_workspace(board)
    page = opened_at(board)
    token = re.search(
        r'data-stream-rendered="([^"]+)"', drawn(page).parts["stream-page"].html
    )
    assert token is not None
    made: list[str] = []

    def commit() -> None:
        made.append(committed(git, OTHER_BRANCH, {"more.py": b"more\n"}))

    message = after_the_open(page, (token[1],), commit)
    assert message.data != stream.REFRESH
    assert TARGET.findall(str(message.data)) == ["stream-page", f"card-{OTHER}"]
    assert made[0][:7] in str(message.data)


@pytest.mark.parametrize(
    ("tail", "old"),
    [("/", "page"), (f"/tasks/{SLUG}", "panel"), (f"/tasks/{SLUG}", "since")],
)
def test_a_page_behind_the_kept_version_gets_one_refresh_first(
    board: Board, tail: str, old: str
) -> None:
    a_workspace(board)
    page = opened_at(board, tail)
    seen = anyio.run(anyio.to_thread.run_sync, page.seen)
    current = (seen.stamp.version, seen.stamp.rendered)
    rendered = {
        "page": ("0000000000000000",),
        "panel": (seen.stamp.version, "0000000000000000.0000000000000000"),
        "since": current,
    }[old]

    async def check() -> None:
        async with aclosing(
            stream.pushing(page, rendered=rendered, missed=old == "since")
        ) as messages:
            message = await first(messages)
        assert message.data == stream.REFRESH
        assert message.id == seen.stamp.version

    anyio.run(check)


def test_a_page_at_the_kept_version_gets_no_refresh_at_the_open(
    board: Board,
) -> None:
    git = a_workspace(board)
    page = opened_at(board, f"/tasks/{SLUG}")
    seen = anyio.run(anyio.to_thread.run_sync, page.seen)
    rendered = (seen.stamp.version, seen.stamp.rendered)
    assert not stream.behind(rendered, seen.stamp)

    def commit() -> None:
        committed(git, OTHER_BRANCH, {"more.py": b"more\n"})

    message = after_the_open(page, rendered, commit)
    assert message.data != stream.REFRESH
    pushed = TARGET.findall(str(message.data))
    assert pushed == ["stream-page", f"card-{OTHER}", "stream-panel"]


@pytest.mark.parametrize(
    "at",
    [
        None,
        "",
        "/assets/lem.css",
        "/elsewhere/shop/",
        "{base}/stream",
        "/{host}/other/",
    ],
)
def test_an_address_that_is_no_page_of_the_workspace_keeps_the_refresh(
    board: Board, at: str | None
) -> None:
    a_workspace(board)
    page = opened_at(board)
    named = None if at is None else at.format(base=board.base, host=path(board)["host"])
    assert address.at(page.request, space_of(board), named) is None


def test_a_card_whose_branch_has_a_commit_of_its_own_shows_the_commit_and_its_age(
    board: Board, monkeypatch: pytest.MonkeyPatch
) -> None:
    git = a_workspace(board)
    tip = git.branches[OTHER_BRANCH]
    made = git.objects[tip].committed
    later = datetime.fromtimestamp(made, UTC) + timedelta(seconds=125)
    monkeypatch.setattr(clock, "now", lambda: later)
    git.branches["fix/drop-a-col"] = git.branches["main"]
    page = drawn(opened_at(board)).parts
    card = page[f"card-{OTHER}"].html
    chip = re.search(
        r'<span class="tag"[^>]*title="([^"]*)"[^>]*>(.*?)</span></span>', card
    )
    assert chip is not None, card
    assert chip[1] == model_subject(git, tip)
    words = re.sub(r"<[^>]+>", "", chip[2])
    assert words == f"{tip[:7]} · 2m 05s ago"
    assert f'data-ago="{made * 1000}"' in chip[2]
    alone = page["card-drop-a-col"].html
    assert "code-commit" not in alone


def test_a_card_outside_building_and_checks_shows_no_commit(board: Board) -> None:
    git = a_workspace(board)
    before = read(board, OTHER)
    tasks.update(
        board.state,
        OTHER,
        lambda found: replace(found, task=replace(found.task, status="open")),
        before.revision,
    )
    card = drawn(opened_at(board)).parts[f"card-{OTHER}"].html
    assert "code-commit" not in card
    assert git.branches[OTHER_BRANCH][:7] not in card


def model_subject(git: ModelGit, sha: str) -> str:
    return cast("str", git.objects[sha].message.splitlines()[0])


def test_a_workspace_taken_off_the_list_draws_no_parts_and_takes_the_refresh(
    board: Board,
) -> None:
    a_workspace(board)
    page = opened_at(board)
    sent = drawn(page)
    workspaces.changed(board.home, str(board.checkout), add=False)
    seen = anyio.run(anyio.to_thread.run_sync, page.seen)
    assert seen.drawn is None
    assert parts.change(sent, seen.drawn) == stream.REFRESH
