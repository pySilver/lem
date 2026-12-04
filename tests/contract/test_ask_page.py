"""`lem ask page` on the installed `plannotator`: a real `annotate` page of an ask with a picture,
answered through the page's own endpoint, and its end read as the owner's answer
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac" and "One question,
one record": a page opened from the stored copy shows its picture).

The program runs in the case's own folder (`plannotator_program.py`), so it reads and writes
nothing of the owner's. The Inbox is the fake's, and the terminal is the fake's: the case is about
the page. The case acts as the owner as the page's script does: it asks the page for the picture
the way its renderer asks for a local picture (`/api/image?path=`, Plannotator's
`packages/ui/components/ImageThumbnail.tsx` at `v0.29.17`), then posts his picks to
`/api/feedback` in the form the page writes them.
"""

import base64
import re
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

import httpx
import pytest

from contract.plannotator_program import Program
from fakes.plannotator import FakePlannotator
from fakes.terminal import FakeTerminal
from lem.app.asks import page
from lem.app.asks.at_mac import Mac
from lem.ports.terminal import Pane
from unit.asks import world

if TYPE_CHECKING:
    from collections.abc import Iterator

    from lem.adapters.plannotator import PlannotatorCli
    from lem.ports.plannotator import Page, PageFile, Version
    from lem.ports.plannotator_cards import Card, CardList, Column, NewCard
    from lem.ports.plannotator_inbox import Capabilities, InboxStatus, Message, Sent
    from lem.ports.plannotator_pages import AnnotateEnd
    from lem.ports.plannotator_threads import Thread
    from lem.records.ask_steps import Page as Shown

SESSION = "S-1"
FORM = "Which export form, A or B?"
# A picture of one pixel, as a PNG file.
PIXEL = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)
ASK = world.TWO_ASK.replace(
    "# The export form\n", "# The export form\n\n![The two forms](forms.png)\n", 1
)
PICTURE = re.compile(r"!\[[^\]]*\]\((?P<path>[^)\s]+)\)")
# How long the case waits for the page to be on record, and for `lem ask page` to end, in
# seconds (an unmeasured estimate: a page is ready in under a second on this Mac).
WAIT = 30


@dataclass
class PagesHere:
    """The installed program's pages, and the fake's Inbox and Board."""

    pages: PlannotatorCli
    inbox: FakePlannotator

    def version(self) -> Version:
        return self.pages.version()

    def annotate(self, where: PageFile, text: str, *, tailscale: bool) -> Page:
        return self.pages.annotate(where, text, tailscale=tailscale)

    def annotated(self, page: Page, seconds: float) -> AnnotateEnd | None:
        return self.pages.annotated(page, seconds)

    def decided(self, page: Page) -> AnnotateEnd | None:
        return self.pages.decided(page)

    def stop(self, page: Page) -> None:
        self.pages.stop(page)

    def status(self) -> InboxStatus:
        return self.inbox.status()

    def capabilities(self) -> Capabilities:
        return self.inbox.capabilities()

    def send(self, message: Message) -> Sent:
        return self.inbox.send(message)

    def thread(self, thread_id: str) -> Thread:
        return self.inbox.thread(thread_id)

    def create(self, card: NewCard) -> Card:
        return self.inbox.create(card)

    def move(self, card_id: str, column: Column, say: str | None) -> Card:
        return self.inbox.move(card_id, column, say)

    def say(self, card_id: str, text: str) -> Card:
        return self.inbox.say(card_id, text)

    def cards(self) -> CardList:
        return self.inbox.cards()


@pytest.fixture
def installed(tmp_path: Path) -> Iterator[Program]:
    """The installed program in the case's folder; every page it opened stops at the end."""
    program = Program(tmp_path / "plannotator")
    yield program
    program.close()


def page_on_record(checkout: Path) -> Shown:
    """The page `lem ask page` wrote into the ask, once it is there."""
    until = time.monotonic() + WAIT
    while time.monotonic() < until:
        pages = world.ask_of(checkout).pages
        if pages:
            return pages[0]
        time.sleep(0.1)
    pytest.fail(f"no page on record in {WAIT} s")


def test_a_real_page_shows_the_asks_picture_and_its_answer_is_the_owners(
    installed: Program, tmp_path: Path
) -> None:
    checkout = world.workspace(tmp_path / "shop")
    world.task(checkout)
    inbox = FakePlannotator(session=world.SESSION)
    session = tmp_path / "session"
    world.ask_file(session, ASK)
    (session / "forms.png").write_bytes(PIXEL)
    world.put_ask(checkout, inbox, session / "ask.md")
    (session / "forms.png").unlink()
    ask = world.ask_of(checkout).id
    mac = Mac(
        plannotator=PagesHere(pages=installed.adapter(), inbox=inbox),
        terminal=FakeTerminal(panes={SESSION: Pane(id=SESSION, name=world.SLUG)}),
        session=SESSION,
        temporary=str(tmp_path / "tmp"),
    )
    with ThreadPoolExecutor(max_workers=1) as pool:
        waiting = pool.submit(page.page, checkout, world.SLUG, (ask, False), mac)
        shown = page_on_record(checkout)
        text = (world.folder_of(checkout) / shown.path).read_text(encoding="utf-8")
        found = PICTURE.search(text)
        assert found is not None
        picture = httpx.get(
            f"{shown.address}/api/image", params={"path": found["path"]}, timeout=WAIT
        )
        assert picture.status_code == httpx.codes.OK
        assert picture.content == PIXEL
        picked = world.answer(1, FORM, "Answer: A (your recommendation)")
        body = {"feedback": world.feedback(picked), "annotations": []}
        posted = httpx.post(f"{shown.address}/api/feedback", json=body, timeout=WAIT)
        assert posted.json()["ok"] is True
        paged = waiting.result(timeout=WAIT)
    assert (paged.ended, paged.page) == ("answered", 1)
    after = world.ask_of(checkout)
    assert [
        (one.state, one.answer.source if one.answer else None)
        for one in after.questions
    ] == [
        ("answered", "page"),
        ("open", None),
    ]
    assert Path(found["path"]).is_absolute()
