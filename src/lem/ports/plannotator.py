"""The `Plannotator` port: the pages Lem opens for the owner and his answers on them, and a task's
thread in the Plannotator Inbox (`docs/plans/2026-12-03-plannotator-port.md`). `PageFile` is no
record: no store writes it.

Each record of the port's modules (`plannotator_pages`, `plannotator_inbox`,
`plannotator_threads`, `plannotator_list`) holds only the keys Lem reads. Each key is required
where Plannotator always prints it, so a key that a release renames or leaves out fails the
decode with an error that names it, never an empty answer. A key Lem does not read is read past,
so a key a release adds fails no page (`lem.records.base`). The outputs are Plannotator 0.29.17's
and 0.29.18's, read from its source at the tags `v0.29.17` and `v0.29.18` and from runs of the
program on 2026-12-03 and 2026-12-04.

A page is one run of `plannotator annotate`, which ends when the owner answers: every page Lem
opens through this port is an annotate page (the owner's "obvious choice A1" of 2026-12-03); a
talk's page is the Inbox's own thread, which agterm shows (`app/asks/thread_page.py`). `Page`
names it by its process and its file, so the end can be read after the open returned.
"""

from typing import TYPE_CHECKING, Literal, Protocol

from lem.ports.plannotator_messages import Messages, Threads
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.plannotator_inbox import InboxStatus
    from lem.ports.plannotator_pages import AnnotateEnd

type PageKind = Literal["annotate"]


class PageFile(Frozen, frozen=True, kw_only=True):
    """Where a page's files go: a folder of Lem's own (a task's folder), and the page's name, a
    word of small letters, digits and dashes. Each open makes a new folder `NAME-N` in it, so no
    page reads or writes another's file. `before` are the documents the page shows before its
    text, each by its absolute path where it is, never a copy: the explainer of the criteria's
    page, then the version of the mockup the owner approved (`app/asks/page_made.py`); none for
    every other page."""

    folder: str
    name: str
    before: tuple[str, ...] = ()


class Page(Frozen, frozen=True, kw_only=True):
    """A page that runs: its kind, the document it shows, its address, and the process of
    `plannotator` that serves it."""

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
    `seconds`; a decision the page printed is read at once, while its program may still run
    (`decided`), or None when it printed none."""

    def annotate(self, where: PageFile, text: str, *, tailscale: bool) -> Page: ...
    def annotated(self, page: Page, seconds: float) -> AnnotateEnd | None: ...
    def decided(self, page: Page) -> AnnotateEnd | None: ...
    def stop(self, page: Page) -> None: ...


class Inbox(Messages, Threads, Protocol):
    """The Inbox: whether it runs, a message to a task's thread, a thread, the list of the
    project's threads."""

    def status(self) -> InboxStatus: ...


class Plannotator(Pages, Inbox, Protocol):
    """The whole port, and the version of the program behind it."""

    def version(self) -> Version: ...
