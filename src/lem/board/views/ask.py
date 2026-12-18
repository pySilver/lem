"""What a page asks of a workspace when `gather.py` reads it: who asks, at what minute, at which
version, the place, Lem's home, git's facts, the terminal's list of sessions, the branches the
board server keeps, and the lines of an open that wait as it keeps them."""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.app.owner.merge_bases import Bases

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app.owner.line_looks import LineWaits
    from lem.app.sessions.listing import Listed
    from lem.board.inputs.layout import Viewer
    from lem.board.views.backlog.kept import Shelf
    from lem.board.views.branch import Branched, Branches
    from lem.board.views.world import Clock, Place


@dataclass(frozen=True, kw_only=True, slots=True)
class Ask:
    """The page's viewer, minute, version and workspace facts. Reuse the server's backlog and
    branch reads, asking git once per missing tip. Keep unasked sources distinct from empty
    answers and the server's waiting lines oldest first (`pages/heard.py`).
    """

    viewer: Viewer
    clock: Clock
    version: str
    place: Place
    home: Path
    bases: Bases = field(default_factory=Bases)
    git: Branches | None = None
    listed: Mapping[str, Listed] | None = None
    kept: Mapping[str, Branched] | None = None
    shelf: Shelf | None = None
    lines: tuple[LineWaits, ...] = ()
