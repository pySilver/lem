"""The `Plannotator` port: the pages Lem opens for the owner and his answers on them, and a task's
thread in the Plannotator Inbox and its card on the Inbox's Board
(`docs/plans/2026-12-03-plannotator-port.md`).

Each record of the port's modules (`plannotator_pages`, `plannotator_interview`,
`plannotator_facts`, `plannotator_inbox`, `plannotator_threads`, `plannotator_cards`) holds only
the keys Lem reads. Each key is required where Plannotator always prints it, so a key that a
release renames or leaves out fails the decode with an error that names it, never an empty
answer. A key Lem does not read is read past, so a key a release adds fails no page
(`lem.records.base`). The outputs are Plannotator 0.29.17's, read from its source at the tag
`v0.29.17` and from runs of the program on 2026-12-03.

A page is one run of `plannotator`, which ends when the owner answers. `Page` names it by its
process and its file, so the end can be read after the open returned.
"""

from typing import TYPE_CHECKING, Literal, Protocol

from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.plannotator_cards import Card, CardList, Column, NewCard
    from lem.ports.plannotator_facts import Facts, FactsEnd
    from lem.ports.plannotator_inbox import Capabilities, InboxStatus, Message, Sent
    from lem.ports.plannotator_interview import Interview, InterviewEnd
    from lem.ports.plannotator_pages import AnnotateEnd
    from lem.ports.plannotator_threads import Thread

type PageKind = Literal["annotate", "interview", "facts"]


class PageFile(Frozen, frozen=True, kw_only=True):
    """Where a page's files go: a folder of Lem's own (a task's folder), and the page's name, a
    word of small letters, digits and dashes. Each open makes a new folder `NAME-N` in it, so no
    page reads or writes another's file."""

    folder: str
    name: str


class Page(Frozen, frozen=True, kw_only=True):
    """A page that runs: its kind, the document or the bundle it shows, its address, and the
    process of `plannotator` that serves it."""

    kind: PageKind
    document: str
    url: str
    pid: int


class Version(Frozen, frozen=True, kw_only=True):
    """What `plannotator --version` prints: the number as text, and its parts to compare."""

    text: str
    parts: tuple[int, ...]


class Pages(Protocol):
    """Open a page, read its end, stop it. An end is None while the page still runs after
    `seconds`."""

    def annotate(self, where: PageFile, text: str, *, tailscale: bool) -> Page: ...
    def interview(
        self, where: PageFile, bundle: Interview, *, tailscale: bool
    ) -> Page: ...
    def facts(self, where: PageFile, bundle: Facts, *, tailscale: bool) -> Page: ...
    def annotated(self, page: Page, seconds: float) -> AnnotateEnd | None: ...
    def interviewed(self, page: Page, seconds: float) -> InterviewEnd | None: ...
    def checked(self, page: Page, seconds: float) -> FactsEnd | None: ...
    def stop(self, page: Page) -> None: ...


class Inbox(Protocol):
    """The Inbox: whether it runs, its switches, a message to a task's thread, a thread."""

    def status(self) -> InboxStatus: ...
    def capabilities(self) -> Capabilities: ...
    def send(self, message: Message) -> Sent: ...
    def thread(self, thread_id: str) -> Thread: ...


class Board(Inbox, Protocol):
    """The Inbox, and the cards of the checkout's project on its Board."""

    def create(self, card: NewCard) -> Card: ...
    def move(self, card_id: str, column: Column, say: str | None) -> Card: ...
    def say(self, card_id: str, text: str) -> Card: ...
    def cards(self) -> CardList: ...


class Plannotator(Pages, Board, Protocol):
    """The whole port, and the version of the program behind it."""

    def version(self) -> Version: ...
