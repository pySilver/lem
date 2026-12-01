"""The board is a view (the owner's ruling of 2026-12-01, "The board only shows things"): no page of
the afternoon, in any view or tab of a task's panel, at the Mac or through the tailnet door, holds
a form, a post or a submit button; the app answers a write at the addresses of its one act and of
the server's own work alone; a row that waits goes to the task's session at the Mac and links to
its thread in the Inbox through the door; and a record that Lem 0.4.5 wrote, with an answer and a
merge of its board and the owner's Seen, still reads and draws."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace
from starlette.routing import Route

from fakes.records import MOMENT, record
from fixtures.board import waiting
from fixtures.board.beside import INBOX_MESSAGE, INBOX_TAILNET
from fixtures.board.moments import BASE, NOW
from fixtures.board.receipt import SLUG as RECEIPT
from fixtures.board.shown import VIEWER, ZONE
from lem.addons.peers import routes as peers
from lem.board import app
from lem.board.pages import render
from lem.board.views import pages
from lem.board.views.ask import Ask
from lem.board.views.gather import gather
from lem.board.views.panel.opened import Opened
from lem.board.views.waits import view as waits
from lem.board.views.world import Clock, Place
from lem.model.task.release import BEFORE
from lem.records.journal.task import OwnerAct, StateNoted
from lem.records.landing.merge import Merged
from lem.records.landing.propose import Proposed, Standing
from lem.records.landing.record import Landing, Pull
from lem.records.questions import Answer, Question
from lem.store import places, tasks
from unit.board.pages.markup import Parsed
from unit.board.views.afternoon import world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.inputs.layout import Viewer
    from lem.board.views.world import World

# The owner through the tailnet door: no agterm, no relay.
DOOR = replace(VIEWER, local=False, door=True)
TABS = ("overview", "criteria", "checks", "timeline", "artifacts", "card")
# The one task of the afternoon whose card waits, and its card's page.
ROUNDING = "refund-rounding"
VIEWS = ("tasks", "waits", "backlog", "activity", "done")
# Every write the app takes: the one act, the jump to a joined computer's session, and the
# server's own work (its stop, the update notice, the push of notifications).
WRITES = {
    ("/{host}/{workspace}/tasks/{slug}/session", "POST"),
    ("/{peer}/{workspace}/agterm/{session}", "POST"),
    ("/api/server/stop", "POST"),
    ("/api/server/update", "POST"),
    ("/api/push/subscribe", "POST"),
    ("/api/push/unsubscribe", "POST"),
    ("/api/push/test", "POST"),
}


def viewers() -> list[object]:
    """Each view and each tab of a task's panel, at the Mac and through the door."""
    found: list[object] = []
    for where, viewer in (("mac", VIEWER), ("door", DOOR)):
        found.extend(
            pytest.param(replace(viewer, view=view), id=f"{where}-{view}")
            for view in VIEWS
        )
        found.extend(
            pytest.param(
                replace(viewer, task=ROUNDING if tab == "card" else RECEIPT, tab=tab),
                id=f"{where}-panel-{tab}",
            )
            for tab in TABS
        )
    return found


def page_of(seen: World) -> str:
    """The HTML of the page the world's viewer asks for, its card's step on the card's page."""
    viewer = seen.viewer
    opened = Opened(page=waiting.CARD) if viewer.tab == "card" else Opened()
    return render.section("page.html", pages.page(seen, opened=opened))


@pytest.mark.parametrize("viewer", viewers())
def test_no_page_holds_a_form_a_post_or_a_submit_button(
    tmp_path: Path, viewer: Viewer
) -> None:
    html = page_of(world(tmp_path, viewer))
    root = Parsed(html).root
    assert not root.all(tag="form")
    assert 'method="post"' not in html.lower()
    assert not [
        button
        for button in root.all(tag="button")
        if button.attrs.get("type") != "button"
    ]
    assert not [node for node in root.all() if "formaction" in node.attrs]


def test_the_app_takes_a_write_only_at_the_addresses_of_its_one_act_and_the_servers_work() -> (
    None
):
    writes = {
        (route.path, method)
        for route in app.routes()
        if isinstance(route, Route)
        for method in route.methods or ()
        if method not in {"GET", "HEAD"}
    }
    assert writes == WRITES
    assert ("/{peer}/{workspace}/agterm/{session}", "POST") in {
        (route.path, method)
        for route in peers.ROUTES
        if isinstance(route, Route)
        for method in route.methods or ()
    }


def test_at_the_mac_a_rows_verb_goes_to_the_tasks_session(tmp_path: Path) -> None:
    shown = waits.waits(world(tmp_path, replace(VIEWER, view="waits")))
    rows = [wait for stack in shown.stacks for wait in stack.waits]
    assert rows
    for row in rows:
        slug = row.href.split("/tasks/")[1].split("/")[0].split("?")[0]
        assert row.go is not None, row.id
        assert row.go.to == f"{BASE}/tasks/{slug}/session"
        assert row.go.label == "Open the session"


def test_through_the_door_a_row_links_to_its_inbox_thread_and_goes_to_no_session(
    tmp_path: Path,
) -> None:
    shown = waits.waits(world(tmp_path, replace(DOOR, view="waits")))
    rows = {wait.id: wait for stack in shown.stacks for wait in stack.waits}
    breaker = rows[waiting.BREAKER.id]
    assert breaker.go is None
    assert breaker.inbox is not None
    assert breaker.inbox.href == f"{INBOX_TAILNET}#thread={INBOX_MESSAGE}"
    gone = rows[waiting.NO_SESSION.id]
    assert gone.go is not None
    assert (gone.go.to, gone.go.label) == (
        f"{BASE}/tasks/{waiting.CART}/session",
        "Open a session at the Mac",
    )
    others = [row for row in rows.values() if row.kind not in {"session", "stopped"}]
    assert others
    assert all(row.go is None for row in others)
    html = render.section(
        "page.html", pages.page(world(tmp_path / "page", replace(DOOR, view="waits")))
    )
    verbs = Parsed(html).root.all(cls="wr-verb")
    assert verbs
    assert not [verb for verb in verbs if "data-action" in verb.attrs]


def old_record(slug: str, *, seen: bool = True) -> bytes:
    """A landed task as Lem 0.4.5 wrote it: his answer the board took from the phone, his merge
    from the board's confirm step that stood, the merge agent's careful merge, and his Seen
    (none with `seen` false)."""
    asked = Question(
        id=f"breaker:{slug}:1:20261125T100000Z",
        topic="breaker",
        question=f"Breaker 1 of {slug}: help, park or drop the task?",
        options=("help", "park", "drop"),
        asked=MOMENT,
        answer=Answer(
            option="help",
            label="Help",
            note="Keep the column.",
            source="board",
            via="door",
            device="phone",
            agent="Mozilla/5.0 (iPhone)",
            at=MOMENT + timedelta(minutes=5),
        ),
    )
    proposed = Proposed(
        tip="a" * 40,
        base="b" * 40,
        green=True,
        who_acts="owner",
        careful=True,
        at=MOMENT + timedelta(hours=1),
    )
    landing = Landing(
        phase="merged",
        pull=Pull(number=44, url="https://github.com/o/r/pull/44", title="feat: it"),
        proposed=proposed,
        standing=Standing(
            tip="a" * 40,
            reasons_digest="d" * 16,
            by_act="board",
            at=MOMENT + timedelta(hours=2),
        ),
        merged=Merged(
            by="merger",
            via="board",
            commit="c" * 40,
            merged_head="a" * 40,
            parent="b" * 40,
            destination="main",
            base_merged="b" * 40,
            at=MOMENT + timedelta(hours=3),
        ),
        seen=MOMENT + timedelta(hours=4) if seen else None,
    )
    acts = tuple(
        OwnerAct(at=MOMENT + timedelta(minutes=minute), act=act, via=via)
        for minute, act, via in (
            (1, "start", "local"),
            (5, "answer", "door"),
            (120, "merge", "local"),
            (240, "seen", "door"),
        )
    )
    states = (
        StateNoted(at=MOMENT, status="shaping", line="the shape starts"),
        StateNoted(at=MOMENT + timedelta(hours=3), status="landed", line="merged"),
    )
    made = record(slug, status="landed", questions=(asked,))
    written = replace(
        made,
        release=BEFORE,
        landing=landing,
        journal=tuple(sorted((*states, *acts), key=lambda entry: entry.at)),
    )
    return msgspec.json.encode(written)


def laid(tmp_path: Path, slug: str, body: bytes) -> Path:
    """A workspace whose one task's record holds `body`, as written; its checkout."""
    checkout = tmp_path / "shop"
    (checkout / ".git").mkdir(parents=True)
    (checkout / ".lem").mkdir()
    folder = places.task_folder(places.state_of(checkout), slug)
    folder.mkdir(parents=True)
    (folder / tasks.RECORD).write_bytes(body)
    return checkout


def test_a_record_of_lem_0_4_5_with_a_board_answer_merge_and_seen_reads_and_draws(
    tmp_path: Path,
) -> None:
    slug = "old-board-task"
    checkout = laid(tmp_path, slug, old_record(slug))
    found = tasks.read(places.state_of(checkout), slug)
    assert found.landing is not None
    assert found.landing.seen is not None
    assert found.landing.standing is not None
    assert found.landing.standing.by_act == "board"
    answer = found.task.questions[0].answer
    assert answer is not None
    assert (answer.source, answer.via, answer.device) == ("board", "door", "phone")
    for view in ("tasks", "waits", "done", "activity"):
        seen = gather(checkout, ask_of(tmp_path, replace(VIEWER, view=view)))
        assert render.section("page.html", pages.page(seen))
    for tab in ("overview", "timeline"):
        viewer = replace(VIEWER, task=slug, tab=tab)
        drawn = render.section(
            "page.html", pages.page(gather(checkout, ask_of(tmp_path, viewer)))
        )
        assert f'data-task="{slug}"' in drawn
    shown = waits.waits(
        gather(checkout, ask_of(tmp_path, replace(VIEWER, view="waits")))
    )
    assert not shown.stacks


def test_a_careful_change_the_merge_agent_merged_is_in_done_and_waits_for_nothing(
    tmp_path: Path,
) -> None:
    slug = "careful-merged-task"
    checkout = laid(tmp_path, slug, old_record(slug, seen=False))
    kanban = gather(checkout, ask_of(tmp_path, replace(VIEWER, view="tasks")))
    root = Parsed(render.section("page.html", pages.page(kanban))).root
    assert root.one(id_="col-done").all(id_=f"card-{slug}")
    assert not root.one(id_="col-you").all(id_=f"card-{slug}")
    shown = waits.waits(
        gather(checkout, ask_of(tmp_path, replace(VIEWER, view="waits")))
    )
    assert not shown.stacks


def ask_of(folder: Path, viewer: Viewer) -> Ask:
    """The page of `viewer` over a workspace of one task, at the fixture's minute."""
    return Ask(
        viewer=viewer,
        clock=Clock(now=NOW, zone=ZONE),
        version="v1",
        place=Place(repo="shop", base="main", path=str(folder / "shop")),
        home=folder / "home",
    )
