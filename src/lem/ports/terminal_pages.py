"""The pages of the `Terminal` port: a page of a web address in a session's overlay, which the
owner answers there (`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the
Mac"). Like a session Lem opens, a page Lem shows takes no focus.

A page's load is what agterm's tree says of it (`htmlOverlays`: `state`, `error` and `page`,
agterm's reference, read 2026-12-11), never its page id, which agterm gives also for a load that
fails (`docs/plans/2026-12-10-question-page-is-the-inbox-thread.md`, card O8a).
"""

from typing import TYPE_CHECKING, Protocol

from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.ports.terminal import Unreadable


class Load(Frozen, frozen=True, kw_only=True):
    """A page's load in a session's overlay: its state (`loading`, `loaded` or `failed`, None
    when the terminal gives none), the error of a load that failed, and the address the page
    shows now, which a click or a redirect may have changed."""

    state: str | None = None
    error: str | None = None
    address: str | None = None


class TerminalPages(Protocol):
    """A page of a web address in a session's overlay, which the owner answers there: its open
    with no focus taken (its page id), the pages the session's overlays show now (`Unreadable`
    when the tree cannot be read), the load of one of them (None once no overlay shows it), the
    close of the overlay while it still shows the page, and whether another Mac presents the
    session, where the page then opens."""

    def overlay(self, session: str, url: str) -> str: ...
    def overlays(self, session: str) -> tuple[str, ...] | Unreadable: ...
    def load(self, session: str, page: str) -> Load | Unreadable | None: ...
    def close_overlay(self, session: str, page: str) -> None: ...
    def presented(self, session: str) -> bool: ...
