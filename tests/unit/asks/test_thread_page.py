"""A talk's page at the Mac is the task's Inbox thread alone over the session (task 2 of
`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`): criterion 2, `lem ask page` opens
the thread at the address the Inbox's status prints, with `?thread-tab=ID#thread=ID`, takes no
focus, marks the session as waiting and ends with the end on record; criterion 3, a session
another Mac presents opens the Inbox's tailnet address; criterion 8, a page that cannot show is one
line with why, the thread's link and `lem doctor`, and nothing is sent again.
"""

import json
import os
import subprocess
import sys
from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.adapters import agterm_tree, terminal_agterm
from lem.app.asks import thread_page, took_typed
from lem.app.asks.took_out import Typed
from lem.app.decisions.writing import updated
from lem.cli.ask import page as page_command
from lem.hooks import page_mark
from lem.kernel.errors import Refusal
from lem.model.asks import kept, thread_address
from lem.ports.faults import Unanswered
from lem.ports.terminal_pages import Load
from lem.store import places
from unit.asks import pages, world

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.plannotator import FakePlannotator
    from lem.app.asks.at_mac import Mac
    from lem.ports.plannotator_inbox import InboxStatus
    from lem.records.ask_steps import Page
    from lem.records.asks import Ask

# The Inbox's address on this Mac and on the tailnet, as `plannotator inbox status` prints them.
LOCAL = "http://localhost:50026/"
TAILNET = "https://macbook.tail1234.ts.net:50026/"
# The address `urlHost: "plannotator.localhost"` gives the Inbox, which agterm does not load.
BLOCKED = "http://plannotator.localhost:50026/"


@dataclass
class Inbox(pages.Pages):
    """The owner's Inbox at the address `url` (None when it gives none), and the tailnet
    address `tailnet`."""

    url: str | None = LOCAL

    def status(self) -> InboxStatus:
        return replace(super().status(), url=self.url)


@dataclass
class Busy(pages.Tree):
    """agterm's tree, whose overlay slot of the session shows another page."""

    def overlay(self, session: str, url: str) -> str:
        raise Unanswered("agtermctl", "overlay already open")


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """The task in its interview, a talk."""
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


def put_page(checkout: Path, inbox: FakePlannotator) -> Ask:
    """A talk's page of two questions, put in the task's Inbox thread."""
    path = world.ask_file(checkout.parent / "session", world.TWO_ASK)
    world.put_ask(checkout, inbox, path)
    ask = world.ask_of(checkout)
    assert ask.at_mac
    return ask


def thread_of(ask: Ask) -> tuple[str, str]:
    """The thread's id and its link, from the ask's receipt."""
    assert ask.receipt is not None
    return ask.receipt.thread_id, ask.receipt.url


def answered(checkout: Path, inbox: FakePlannotator, ask: Ask) -> None:
    """His words typed in the session for both questions of the ask."""
    for number, words in ((1, "A"), (2, "Yes")):
        given = Typed(question=f"{ask.id}/{number}", words=words)
        took_typed.took(checkout, world.SLUG, given, inbox)


def page_of(checkout: Path, ask: Ask, number: int = 1) -> Page:
    """The page `number` of the ask, as the record holds it now."""
    now = next(one for one in world.read(checkout).task.asks if one.id == ask.id)
    return next(one for one in now.pages if one.number == number)


def marker_of(mac: Mac) -> Path:
    """The small file of the page shown over the task's session."""
    found = page_mark.path(mac.temporary, mac.session)
    assert found is not None
    return found


def refused(checkout: Path, ask: Ask, mac: Mac) -> Refusal:
    """`lem ask page` of the ask, refused."""
    with pytest.raises(Refusal) as caught:
        pages.shown(checkout, ask.id, mac)
    return caught.value


def assert_the_line(said: Refusal, ask: Ask, why: str) -> None:
    """The one line of criterion 8: the page did not open, why, the thread's link and `lem
    doctor`."""
    _, link = thread_of(ask)
    assert said.code == thread_page.CODE
    assert why in said.why
    assert link in said.fix
    assert "lem doctor" in said.fix


def test_criterion_2_the_thread_s_address_is_the_inbox_s_with_the_thread_alone() -> (
    None
):
    assert (
        thread_address.address_of(LOCAL, "msg_01ABC")
        == "http://localhost:50026/?thread-tab=msg_01ABC#thread=msg_01ABC"
    )
    assert (
        thread_address.address_of("http://localhost:50026", "msg_01ABC")
        == "http://localhost:50026/?thread-tab=msg_01ABC#thread=msg_01ABC"
    )


# Criterion 2: the thread alone opens over the session, with no focus taken, while the session
# shows its waiting mark and the page's file holds this command's process; the page ends with
# its end on record and closes its overlay.
def test_criterion_2_the_page_is_the_thread_alone_over_the_session(
    checkout: Path, tmp_path: Path
) -> None:
    inbox = Inbox(session=world.SESSION)
    tree = pages.tree()
    mac = pages.mac_of(inbox, tree, tmp_path)
    ask = put_page(checkout, inbox)
    thread_id, _ = thread_of(ask)
    seen: list[int | None] = []

    def owner_answers() -> None:
        seen.append(page_mark.pid_of(marker_of(mac)))
        assert tree.marks == {pages.SESSION: "waiting"}
        answered(checkout, inbox, ask)

    tree.then = owner_answers
    paged = pages.shown(checkout, ask.id, mac)
    address = f"{LOCAL}?thread-tab={thread_id}#thread={thread_id}"
    assert tree.pages_opened == [(pages.SESSION, address)]
    assert inbox.pages == []
    assert seen == [os.getpid()]
    assert not any(pane.selected for pane in tree.panes.values())
    assert (paged.ended, paged.address, paged.took) == ("answered", address, None)
    assert page_of(checkout, ask).address == address
    assert tree.overlaid[pages.SESSION] == []
    assert not marker_of(mac).exists()


# Criterion 2: his click on the Inbox link of the thread stays on its origin, and the page waits
# on; his close of the overlay ends it `dismissed`, its questions still in the thread.
def test_criterion_2_his_close_of_the_thread_ends_the_page_with_the_thread_s_link(
    checkout: Path, tmp_path: Path
) -> None:
    inbox = Inbox(session=world.SESSION)
    tree = pages.tree()
    mac = pages.mac_of(inbox, tree, tmp_path)
    ask = put_page(checkout, inbox)
    _, link = thread_of(ask)

    def owner_goes_to_the_inbox_then_closes() -> None:
        tree.loads["page-1"] = Load(state="loaded", address=LOCAL)
        tree.then = tree.overlaid[pages.SESSION].clear

    tree.then = owner_goes_to_the_inbox_then_closes
    paged = pages.shown(checkout, ask.id, mac)
    assert paged.ended == "dismissed"
    assert link in paged.say
    assert f"lem ask page {world.SLUG} {ask.id} --again" in paged.say
    assert world.ask_of(checkout).dismissed is not None
    assert page_of(checkout, ask).ended == "dismissed"


# Criterion 2: a talk's page whose send did not reach the Inbox opens no thread, and the
# refusal sends it again with `lem ask show`.
def test_criterion_2_an_ask_with_no_receipt_opens_no_thread(
    checkout: Path, tmp_path: Path
) -> None:
    inbox = Inbox(session=world.SESSION)
    tree = pages.tree()
    ask = put_page(checkout, inbox)
    unsent = replace(ask, receipt=None)
    updated(checkout / places.STATE, world.SLUG, partial(kept.kept, ask=unsent))
    said = refused(checkout, ask, pages.mac_of(inbox, tree, tmp_path))
    assert said.code == "ask-unsent"
    assert f"lem ask show {world.SLUG}" in said.fix
    assert tree.pages_opened == []


def seeded(checkout: Path, ask: Ask, pid: int) -> None:
    """A page of the ask on record with no end, whose `lem ask page` is the process `pid`."""
    page = replace(world.opened(checkout, ask), pid=pid)
    current = world.ask_of(checkout)
    written = replace(current, pages=(*current.pages[:-1], page))
    updated(checkout / places.STATE, world.SLUG, partial(kept.kept, ask=written))


def ended_last(checkout: Path) -> None:
    """The ask's last page ended as Lem's stop."""
    current = world.ask_of(checkout)
    last = replace(current.pages[-1], ended="stopped")
    written = replace(current, pages=(*current.pages[:-1], last))
    updated(checkout / places.STATE, world.SLUG, partial(kept.kept, ask=written))


# Criterion 2: a page on record with no end holds the next page back while its own `lem ask
# page` runs, and not once that process is gone.
def test_criterion_2_a_thread_page_runs_while_its_own_process_runs(
    checkout: Path, tmp_path: Path
) -> None:
    inbox = Inbox(session=world.SESSION)
    tree = pages.tree()
    mac = pages.mac_of(inbox, tree, tmp_path)
    ask = put_page(checkout, inbox)
    seeded(checkout, ask, os.getpid())
    assert refused(checkout, ask, mac).code == "page-open"
    ended_last(checkout)
    gone = subprocess.Popen([sys.executable, "-c", ""])
    gone.wait()
    seeded(checkout, ask, gone.pid)
    tree.then = lambda: answered(checkout, inbox, ask)
    assert pages.shown(checkout, ask.id, mac).ended == "answered"


# Criterion 3: a session another Mac presents opens the thread at the Inbox's tailnet address,
# though the address of this Mac is one agterm does not load.
def test_criterion_3_a_presented_session_opens_the_thread_on_the_tailnet(
    checkout: Path, tmp_path: Path
) -> None:
    inbox = Inbox(session=world.SESSION, url=BLOCKED, tailnet=TAILNET)
    tree = pages.tree()
    tree.presenting.add(pages.SESSION)
    mac = pages.mac_of(inbox, tree, tmp_path)
    ask = put_page(checkout, inbox)
    thread_id, _ = thread_of(ask)
    tree.then = lambda: answered(checkout, inbox, ask)
    paged = pages.shown(checkout, ask.id, mac)
    address = f"{TAILNET}?thread-tab={thread_id}#thread={thread_id}"
    assert tree.pages_opened == [(pages.SESSION, address)]
    assert paged.ended == "answered"


# Criteria 3 and 8: a presented session whose Inbox has no tailnet address gets the line, and
# no overlay opens.
def test_criterion_3_a_presented_session_with_no_tailnet_address_gets_the_line(
    checkout: Path, tmp_path: Path
) -> None:
    inbox = Inbox(session=world.SESSION)
    tree = pages.tree()
    tree.presenting.add(pages.SESSION)
    ask = put_page(checkout, inbox)
    sent = len(inbox.messages)
    said = refused(checkout, ask, pages.mac_of(inbox, tree, tmp_path))
    assert_the_line(said, ask, "no address on the tailnet")
    assert tree.pages_opened == []
    assert len(inbox.messages) == sent
    assert world.ask_of(checkout).pages == ()


# Criterion 8: an Inbox at an address agterm does not load gets the line before any overlay.
def test_criterion_8_an_address_agterm_does_not_load_gets_the_line(
    checkout: Path, tmp_path: Path
) -> None:
    inbox = Inbox(session=world.SESSION, url=BLOCKED)
    tree = pages.tree()
    ask = put_page(checkout, inbox)
    sent = len(inbox.messages)
    said = refused(checkout, ask, pages.mac_of(inbox, tree, tmp_path))
    assert_the_line(said, ask, BLOCKED)
    assert tree.pages_opened == []
    assert len(inbox.messages) == sent


# Criterion 8: the overlay's load is redirected to another origin, or fails: the page ends as
# Lem's stop, its overlay closes, and the line says why.
@pytest.mark.parametrize(
    ("load", "why"),
    [
        (
            Load(state="loaded", address=f"{BLOCKED}?thread-tab=msg_1"),
            "redirected to http://plannotator.localhost:50026",
        ),
        (
            Load(state="failed", error=f"navigation blocked: {BLOCKED}"),
            f"navigation blocked: {BLOCKED}",
        ),
    ],
)
def test_criterion_8_a_load_that_fails_ends_the_page_with_the_line(
    checkout: Path, tmp_path: Path, load: Load, why: str
) -> None:
    inbox = Inbox(session=world.SESSION)
    tree = pages.tree()
    tree.loads["page-1"] = load
    mac = pages.mac_of(inbox, tree, tmp_path)
    ask = put_page(checkout, inbox)
    sent = len(inbox.messages)
    said = refused(checkout, ask, mac)
    assert_the_line(said, ask, why)
    assert page_of(checkout, ask).ended == "stopped"
    assert tree.overlaid[pages.SESSION] == []
    assert not marker_of(mac).exists()
    assert len(inbox.messages) == sent


# Criterion 8: an overlay agterm does not open ends the page as Lem's stop, with the line and
# the command to run once the slot is free.
def test_criterion_8_an_overlay_agterm_does_not_open_gets_the_line(
    checkout: Path, tmp_path: Path
) -> None:
    inbox = Inbox(session=world.SESSION)
    tree = Busy(panes=pages.tree().panes)
    ask = put_page(checkout, inbox)
    said = refused(checkout, ask, pages.mac_of(inbox, tree, tmp_path))
    assert_the_line(said, ask, "overlay already open")
    assert f"lem ask page {world.SLUG} {ask.id}" in said.fix
    assert page_of(checkout, ask).ended == "stopped"


# Criterion 8: outside agterm, the refusal gives the thread's link, where the owner answers,
# and never says the questions in the terminal.
def test_criterion_8_outside_agterm_the_refusal_gives_the_thread_s_link(
    checkout: Path,
) -> None:
    inbox = Inbox(session=world.SESSION)
    ask = put_page(checkout, inbox)
    _, link = thread_of(ask)
    said = thread_page.outside(checkout, world.SLUG, ask.id)
    assert said is not None
    assert said.code == "no-agterm-session"
    assert link in said.fix
    assert "say its questions" not in said.fix


# Criterion 8: `lem ask page` itself passes that refusal when it runs in no agterm session, never
# the fix that says the questions in the terminal.
def test_outside_agterm_lem_ask_page_is_refused_with_the_thread_s_link(
    checkout: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    inbox = Inbox(session=world.SESSION)
    ask = put_page(checkout, inbox)
    _, link = thread_of(ask)
    monkeypatch.chdir(checkout)
    for name in terminal_agterm.CALLERS:
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(Refusal) as refused:
        page_command.run(page_command.Call(slug=world.SLUG, ask=ask.id))
    assert refused.value.code == "no-agterm-session"
    assert link in refused.value.fix
    assert "say its questions" not in refused.value.fix


# Criterion 8: Lem reads the overlay's load from agterm's tree, as agterm 0.46.1 printed it on
# 2026-12-11 (keys Lem does not read are read past).
def test_criterion_8_the_load_is_read_from_agterm_s_tree() -> None:
    shown = {
        "id": "77E12BBB-A21F-40B3-992A-A96952366909",
        "url": f"{LOCAL}?thread-tab=msg_1#thread=msg_1",
        "state": "failed",
        "error": f"navigation blocked: {BLOCKED}",
        "javascript": True,
        "persistent": True,
    }
    session = {"id": pages.SESSION, "htmlOverlays": [shown]}
    tree = {"result": {"tree": {"workspaces": [{"id": "w", "sessions": [session]}]}}}
    (node,) = agterm_tree.nodes_of(json.dumps(tree))
    assert node.pages is not None
    assert node.pages[0].load() == Load(
        state="failed", error=f"navigation blocked: {BLOCKED}"
    )
