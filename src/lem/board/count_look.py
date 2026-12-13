"""A board workspace's wait facts without the files the views render: read now, or from the board
the server keeps of it.

The lines of an open that wait are read with the look now, each by its session's liveness in
every window (`line_looks.looked`). The board the server keeps holds no line yet, so the look from
it reads the lines' files now and counts each, as when agterm gives no list
(`line_looks.unjudged`): the board's duty `lines` takes a gone pane's file off within a tick.
"""

import os
from typing import TYPE_CHECKING

from lem.app.owner import line_looks, looking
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
    terminal or of git; the lines of an open are read from their files, none in a workspace of
    example tasks."""
    here = found.here
    state = here.where.state
    demo = (state / DEMO).is_file()
    said = (found.listed, found.unknown)
    seen = looking.looked_from(here, found.read, said, found.bases, demo=demo)
    return seen if demo else seen.lined(line_looks.unjudged(state))
