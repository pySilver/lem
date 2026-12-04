"""What agterm's tree says of a session's overlays and of the Macs that show it (agterm's
reference, "tree" and "Remote sessions"; read in the Mac mini's tree on 2026-12-04): each page in
its overlay slots (`htmlOverlays`) by its page id, and, on the Mac a session runs on, whether
another Mac presents it (`presenters`, `presenter: true`). Keys Lem does not read are read past.
"""

import msgspec


class Shown(msgspec.Struct, frozen=True, kw_only=True):
    """A page in an overlay slot of a session: its page id."""

    id: str


class Presenters(msgspec.Struct, frozen=True, kw_only=True):
    """Who shows a session from another Mac: whether one such Mac presents it."""

    presenter: bool = False
