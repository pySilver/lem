"""The pages of the `Terminal` port: a page of a web address in a session's overlay, which the
owner answers there (`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the
Mac"). Like a session Lem opens, a page Lem shows takes no focus.
"""

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from lem.ports.terminal import Unreadable


class TerminalPages(Protocol):
    """A page of a web address in a session's overlay, which the owner answers there: its open
    with no focus taken (its page id), the pages the session's overlays show now (`Unreadable`
    when the tree cannot be read), the close of the overlay while it still shows the page, and
    whether another Mac presents the session, where the page then opens."""

    def overlay(self, session: str, url: str) -> str: ...
    def overlays(self, session: str) -> tuple[str, ...] | Unreadable: ...
    def close_overlay(self, session: str, page: str) -> None: ...
    def presented(self, session: str) -> bool: ...
