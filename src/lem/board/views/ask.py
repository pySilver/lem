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
    """What a page asks of the workspace: who asks, at what minute, at which version, the
    place, Lem's home, git's facts of the tasks' branches (None when git is not asked), the
    terminal's list of sessions by task (None when it was not asked), and the
    branch facts the board server keeps by task (None when it keeps none): a task kept there is
    not read again, and every other task's branch is read from git, its tip once; the
    backlog the board server keeps between its pages (None reads it now); and the lines of an
    open that wait, oldest first, as the board server judged them (`pages/heard.py`; none for a
    page drawn with no server).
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
