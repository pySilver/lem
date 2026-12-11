"""A talk's page at the Mac is the task's Inbox thread alone over the session (task 2 of
`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`): criterion 2, `lem ask page` opens
the thread at the address the Inbox's status prints, with `?thread-tab=ID#thread=ID`, takes no
focus, marks the session as waiting and ends with the end on record; criterion 8, `lem ask page`
outside agterm is refused with the thread's link, never with the questions said in the terminal.
"""

import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from lem.adapters import terminal_agterm
from lem.app.asks import took_typed
from lem.app.asks.took_out import Typed
from lem.cli.ask import page as page_command
from lem.hooks import page_mark
from lem.kernel.errors import Refusal
from unit.asks import pages, world

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.plannotator import FakePlannotator
    from lem.app.asks.at_mac import Mac
    from lem.ports.plannotator_inbox import InboxStatus
    from lem.records.ask_steps import Page
    from lem.records.asks import Ask

# The Inbox's address on this Mac, as `plannotator inbox status` prints it.
LOCAL = "http://localhost:50026/"


@dataclass
class Inbox(pages.Pages):
    """The owner's Inbox at the address `url` (None when it gives none), and the tailnet
    address `tailnet`."""

    url: str | None = LOCAL

    def status(self) -> InboxStatus:
        return replace(super().status(), url=self.url)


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
