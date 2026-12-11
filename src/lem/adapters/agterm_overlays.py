"""What agterm's tree says of a session's overlays and of the Macs that show it (agterm's
reference, "tree" and "Remote sessions"; read in the Mac mini's tree on 2026-12-04): each page in
its overlay slots (`htmlOverlays`) by its page id, with its load (`state`: `loading`, `loaded` or
`failed`; the `error` of a load that failed; and `page`, the address it shows now, read in this
Mac's tree with agterm 0.46.1 on 2026-12-11), and, on the Mac a session runs on, whether another
Mac presents it (`presenters`, `presenter: true`). Keys Lem does not read are read past.
"""

import msgspec

from lem.ports.terminal_pages import Load


class Shown(msgspec.Struct, frozen=True, kw_only=True):
    """A page in an overlay slot of a session: its page id, and its load."""

    id: str
    state: str | None = None
    error: str | None = None
    page: str | None = None

    def load(self) -> Load:
        """The page's load, as the port gives it."""
        return Load(state=self.state, error=self.error, address=self.page)


class Presenters(msgspec.Struct, frozen=True, kw_only=True):
    """Who shows a session from another Mac: whether one such Mac presents it."""

    presenter: bool = False
