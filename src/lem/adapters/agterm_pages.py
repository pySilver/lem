"""A page of a web address in a session's overlay, for the `Terminal` port on agterm
(`terminal_agterm`): its open, the pages the session's overlays show and the load of one, its
close, and whether another Mac presents the session (agterm's reference, `session overlay open
--url`, `session overlay close` and "Remote sessions").

The open names no `--follow`, so agterm opens the page in the background and the owner's selected
session stays selected (`session overlay open` "opens in the background without switching the
user"). It passes `--js`, which a web app needs, and `--persistent`, agterm's saved store of
cookies, so a page's first-visit choices outlive its overlay. agterm's reply names the page by
its id (`result.pageID`; `result.id` is the session's), and the session's `htmlOverlays` in the
tree list it by that id while its slot shows it. A session another Mac presents gets the page on
that Mac, and its tree here still lists it. `session overlay close` names a session and no page,
so the tree is read first: the overlay closes only while it still shows that page.
"""

import json
from typing import TYPE_CHECKING

from lem.adapters.agterm_ctl import TOOL, said
from lem.adapters.agterm_sessions import SESSION, TARGET, AgtermLooks
from lem.ports.faults import Unanswered
from lem.ports.terminal import Unreadable

if TYPE_CHECKING:
    from lem.ports.terminal_pages import Load

OVERLAY = "overlay"
# The key of the reply that names the page: its `id` is the session's (agterm 0.44.1, read on
# 2026-12-04: `{"result":{"id":SESSION,"pageID":PAGE},"ok":true}`).
PAGE_KEY = "pageID"


def page_id(printed: str) -> str:
    """The page id of the reply to `session overlay open --json`."""
    try:
        page = json.loads(printed)["result"][PAGE_KEY]
    except (ValueError, KeyError, TypeError) as error:
        raise Unanswered(TOOL, f"overlay open printed no page id ({error})") from error
    if not isinstance(page, str) or not page:
        raise Unanswered(TOOL, f"overlay open printed no page id: {printed.strip()}")
    return page


class AgtermPages(AgtermLooks):
    """A page in a session's overlay: open, look, close, and the session's presenter."""

    def overlay(self, session: str, url: str) -> str:
        """Show the page at `url` in the session's overlay, with no focus taken; its page
        id."""
        target = self.node(session).id
        printed = said(
            self.environ,
            SESSION,
            OVERLAY,
            "open",
            "--url",
            url,
            "--persistent",
            "--js",
            TARGET,
            target,
            "--json",
        )
        return page_id(printed)

    def overlays(self, session: str) -> tuple[str, ...] | Unreadable:
        """The id of each page the session's overlays show, or why the tree could not be
        read."""
        try:
            node = self.node(session)
        except Unanswered as unanswered:
            return Unreadable(why=unanswered.said)
        return tuple(one.id for one in node.pages or ())

    def load(self, session: str, page: str) -> Load | Unreadable | None:
        """The load of the page `page` in the session's overlay, None once no overlay shows it,
        or why the tree could not be read."""
        try:
            node = self.node(session)
        except Unanswered as unanswered:
            return Unreadable(why=unanswered.said)
        shown = {one.id: one for one in node.pages or ()}
        found = shown.get(page)
        return None if found is None else found.load()

    def close_overlay(self, session: str, page: str) -> None:
        """Close the session's overlay while it still shows the page `page`."""
        node = self.node(session)
        if page not in {one.id for one in node.pages or ()}:
            return
        said(self.environ, SESSION, OVERLAY, "close", TARGET, node.id)

    def presented(self, session: str) -> bool:
        """Whether another Mac presents the session, so a page over it opens on that Mac."""
        presenters = self.node(session).presenters
        return presenters is not None and presenters.presenter
