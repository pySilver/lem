"""The row of a line of an open that waits for the owner with no task, in Waits for you and in the
sidebar (`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`, task 3; the lines come in
with the world, `World.lines`).

The row reads the request and the short words of its kind (`plan-limit-chip-fits-the-card: here
or new?`) and the session it waits in, as agterm names it, else as the line's record keeps it. It
is no task's row: it has no card and no task column, and no reader of a task's row (the pushes,
the Inbox, the stacks, the task's header) meets it. On a page of this Mac its click brings up the
session that asks, in whichever window holds it, and opens nothing (`acts/line.py`); on a page a
joined board relays to this Mac, the click takes the joined jump, as a task's row does
(`peers/jump.py`; decision 11); through the tailnet door it has no click and no Inbox link, and
reads that the line waits in that session at the Mac. In the sidebar the row says the short words
over the request, as a task's row says its verb over the task, and goes to its row in Waits for
you, as a task's row goes to its panel.
"""

import hashlib
from typing import TYPE_CHECKING
from urllib.parse import quote

from lem.board.inputs import clock
from lem.board.inputs.sidebar import LineWaiting
from lem.board.inputs.waits import LineRow
from lem.board.inputs.ways import Go
from lem.board.views import words

if TYPE_CHECKING:
    from lem.app.owner.line_looks import LineWaits
    from lem.board.inputs.text import Icon, Look
    from lem.board.views.world import World

ICON: Icon = "circle-question"
LOOK: Look = "you"
BRING = "Bring up the session that asks"
SINCE = "Since the session asked it"
# The bytes of the digest that tells two lines of one pane apart in a row's id.
DIGEST = 4


def key_of(line: LineWaits) -> str:
    """The pane that asks the line: `SESSION.PANE`, as its file is named."""
    return f"{line.session}.{line.pane}"


def id_of(line: LineWaits) -> str:
    """The row's id in Waits for you, `wait-line-SESSION-PANE-DIGEST`: the digest of its kind,
    request and name tells apart the order lines of one pane."""
    which = repr((line.kind, line.request, line.order)).encode()
    told = hashlib.blake2s(which, digest_size=DIGEST).hexdigest()
    return f"wait-line-{line.session}-{line.pane}-{told}"


def where_of(line: LineWaits) -> str:
    """The session the line waits in: `Waits in session NAME at the Mac`."""
    return f"Waits in session {line.name} at the Mac"


def go_of(world: World, line: LineWaits) -> Go | None:
    """The click that brings up the session that asks the line: at the Mac only, through the
    joined jump on a page a joined board relays; none through the tailnet door."""
    viewer = world.viewer
    if not viewer.local:
        return None
    named = quote(line.session, safe="")
    if viewer.relayed:
        return Go(to=f"{viewer.base}/agterm/{named}", label=BRING)
    return Go(to=f"{viewer.base}/lines/{named}/session", label=BRING)


def row_of(world: World, line: LineWaits) -> LineRow:
    """The line's row in Waits for you."""
    return LineRow(
        id=id_of(line),
        key=key_of(line),
        kind=line.kind,
        look=LOOK,
        icon=ICON,
        said=line.said(),
        line=line.line,
        since=clock.since(line.at, world.clock.now, SINCE),
        where=where_of(line),
        go=go_of(world, line),
    )


def side_of(world: World, line: LineWaits) -> LineWaiting:
    """The line's row in the sidebar: it goes to its row in Waits for you."""
    shown, base = id_of(line), world.viewer.base
    return LineWaiting(
        id=shown.replace("wait-", "w-", 1),
        key=key_of(line),
        look=LOOK,
        icon=ICON,
        said=words.capital(line.short),
        since=clock.since(line.at, world.clock.now, SINCE),
        request=line.request,
        href=f"{base}/waits#{shown}",
        title="\n".join((line.line, where_of(line))),
    )
