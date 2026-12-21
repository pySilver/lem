"""A board workspace's wait facts without the files the views render: read now, or from the board
the server keeps of it.

The lines of an open that wait are read with the look now, each by its session's liveness in
every window (`line_looks.looked`); the look from the board the server keeps takes the lines that
board shows, as its tick judged them (`pages/heard.py`).
"""

import os
from typing import TYPE_CHECKING

from lem.app.owner import looking
from lem.board.duties import context
from lem.board.views.gather import DEMO
from lem.kernel import clock
from lem.settings.board import for_views

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.pages.snapshot import Snapshot
    from lem.store.places import Workspace


def looked(space: Workspace, home: Path) -> looking.Looked:
    """Read the merge basis and the sessions the workspace's pages count."""
    here = context.bound(space, os.environ, home)
    found = for_views(space.checkout, home, os.environ)
    demo = (space.state / DEMO).is_file()
    return looking.looked(
        here,
        clock.now(),
        found.settings.branch,
        own_land=found.own_land,
        demo=demo,
    )


def from_kept(found: Snapshot) -> looking.Looked:
    """The same look from the board the server keeps of the workspace, with no read of the
    terminal or of git, and the lines of an open that board shows (none in a workspace of
    example tasks)."""
    here = found.here
    state = here.where.state
    demo = (state / DEMO).is_file()
    said = (found.listed, found.unknown, found.at)
    seen = looking.looked_from(here, found.read, said, found.bases, demo=demo)
    return seen.lined(found.lines)
