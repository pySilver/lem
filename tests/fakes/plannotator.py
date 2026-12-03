"""The `Plannotator` port a test holds: it keeps the pages, the messages and the cards it was
given, and answers as the test says.

A page's end is the one the test set for the page's name, or None while it has none (the page
still runs). It holds the port's rules that need no program: the heading of its own, no
interview or facts page for a second Mac, and no Inbox or card call when the Inbox does not run
or the Board is off, each with the adapter's code.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from lem.kernel.errors import Fault, Refusal
from lem.ports.plannotator import Page, PageFile, PageKind, Version
from lem.ports.plannotator_cards import Card, CardList, Column, NewCard
from lem.ports.plannotator_facts import Facts, FactsEnd
from lem.ports.plannotator_inbox import (
    Capabilities,
    InboxStatus,
    Message,
    Sent,
    Switch,
    Switches,
)
from lem.ports.plannotator_interview import Interview, InterviewEnd
from lem.ports.plannotator_threads import Author, Thread, ThreadMessage

if TYPE_CHECKING:
    from lem.ports.plannotator_pages import AnnotateEnd

type Shown = str | Interview | Facts
INBOX = "http://localhost:4600"


@dataclass
class FakePlannotator:
    """Pages, messages and cards in memory, and the owner's answers the test set."""

    inbox_runs: bool = True
    board_on: bool = True
    annotate_ends: dict[str, AnnotateEnd] = field(default_factory=dict)
    interview_ends: dict[str, InterviewEnd] = field(default_factory=dict)
    facts_ends: dict[str, FactsEnd] = field(default_factory=dict)
    pages: list[tuple[Page, Shown, bool]] = field(default_factory=list)
    stopped: list[Page] = field(default_factory=list)
    messages: list[tuple[Sent, Message]] = field(default_factory=list)
    board: dict[str, Card] = field(default_factory=dict)

    def version(self) -> Version:
        return Version(text="0.29.17", parts=(0, 29, 17))

    def annotate(self, where: PageFile, text: str, *, tailscale: bool) -> Page:
        page = self.page("annotate", where, ".md")
        if not text.startswith("# ") or not text[2:3].strip():
            raise Fault(
                f"{page.document}: a document Lem writes has a heading of its own"
            )
        self.pages.append((page, text, tailscale))
        return page

    def interview(self, where: PageFile, bundle: Interview, *, tailscale: bool) -> Page:
        return self.goal("interview", where, bundle, tailscale=tailscale)

    def facts(self, where: PageFile, bundle: Facts, *, tailscale: bool) -> Page:
        return self.goal("facts", where, bundle, tailscale=tailscale)

    def goal(
        self,
        kind: PageKind,
        where: PageFile,
        bundle: Interview | Facts,
        *,
        tailscale: bool,
    ) -> Page:
        if tailscale:
            raise Refusal(
                "plannotator-no-tailnet",
                f"no {kind} page for a second Mac",
                "ask on an annotate page",
            )
        page = self.page(kind, where, ".json")
        if not bundle.title.strip():
            raise Fault(f"{page.document}: a bundle's title holds something but spaces")
        self.pages.append((page, bundle, False))
        return page

    def page(self, kind: PageKind, where: PageFile, suffix: str) -> Page:
        number = 1 + sum(
            Path(one.document).stem == where.name for one, _, _ in self.pages
        )
        document = (
            Path(where.folder) / f"{where.name}-{number}" / f"{where.name}{suffix}"
        )
        return Page(
            kind=kind,
            document=str(document),
            url=f"http://localhost:{61200 + len(self.pages)}",
            pid=1000 + len(self.pages),
        )

    def annotated(self, page: Page, seconds: float) -> AnnotateEnd | None:
        return self.annotate_ends.get(Path(page.document).stem)

    def interviewed(self, page: Page, seconds: float) -> InterviewEnd | None:
        return self.interview_ends.get(Path(page.document).stem)

    def checked(self, page: Page, seconds: float) -> FactsEnd | None:
        return self.facts_ends.get(Path(page.document).stem)

    def stop(self, page: Page) -> None:
        self.stopped.append(page)

    def status(self) -> InboxStatus:
        state = "running" if self.inbox_runs else "stopped"
        url = INBOX if self.inbox_runs else None
        return InboxStatus(
            state=state, running=self.inbox_runs, url=url, version="0.29.17"
        )

    def running(self) -> None:
        if not self.inbox_runs:
            raise Refusal(
                "plannotator-no-inbox",
                "the Plannotator Inbox does not run (its state is stopped)",
                "the owner starts it with plannotator inbox --open, then run this again",
            )

    def capabilities(self) -> Capabilities:
        self.running()
        board = Switches(board=Switch(on=self.board_on))
        return Capabilities(text="Board", capabilities=board)

    def send(self, message: Message) -> Sent:
        self.running()
        earlier = [sent for sent, one in self.messages if one.thread == message.thread]
        message_id = f"msg_{len(self.messages) + 1}"
        thread_id = earlier[0].thread_id if earlier else message_id
        sent = Sent(
            message_id=message_id,
            thread_id=thread_id,
            new_thread=not earlier,
            url=f"{INBOX}/t/{thread_id}",
        )
        self.messages.append((sent, message))
        return sent

    def thread(self, thread_id: str) -> Thread:
        self.running()
        shown = tuple(
            ThreadMessage(
                id=sent.message_id,
                author=Author(kind="agent"),
                body=message.body,
                reply_to=message.reply_to,
            )
            for sent, message in self.messages
            if sent.thread_id == thread_id
        )
        return Thread(thread_id=thread_id, messages=shown)

    def carded(self) -> None:
        self.running()
        if not self.board_on:
            raise Refusal(
                "plannotator-board_off",
                "plannotator card was refused: the Board is off",
                "the owner turns the Board on in the Inbox's Settings, Capabilities",
            )

    def create(self, card: NewCard) -> Card:
        self.carded()
        made = Card(
            id=f"crd_{len(self.board) + 1}", title=card.title, column=card.column
        )
        self.board[made.id] = made
        return made

    def move(self, card_id: str, column: Column, say: str | None) -> Card:
        self.carded()
        moved = Card(id=card_id, title=self.board[card_id].title, column=column)
        self.board[card_id] = moved
        return moved

    def say(self, card_id: str, text: str) -> Card:
        self.carded()
        return self.board[card_id]

    def cards(self) -> CardList:
        self.carded()
        return CardList(cards=tuple(self.board.values()), total=len(self.board))
