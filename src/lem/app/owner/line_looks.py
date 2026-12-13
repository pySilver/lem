"""The lines of an open that wait for the owner, as the list of what waits and the board's counts
read them (`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`, task 2; the record is
`records/open_lines.py`, its file `store/open_lines.py`).

A line shows while agterm lists its session, in any open window of this Mac, and an agent runs in
the pane that holds the line's pane token now (`Held.tokens`, as `Node.slot` finds a here shape
after agterm moves its terminal): a pane whose agent left, or that agterm has not drawn, shows no
line, and a session agterm does not list shows none. When agterm gives no list, every line shows,
since it may still wait, and its row names the session as the record keeps it (decision 10): an
empty answer is a fault, not a close ("Agterm is never down", 2026-12-02). The row takes the
session's name as agterm gives it now, else the record's, else the session's id.

The terminal is read only when a line is on record, so a workspace with none pays no read. A file
that does not read is a warning, never a refusal of the look (`store/open_lines.every`). The rows
come oldest first: nothing of the request runs until the owner answers, and no task of it exists
yet to wait elsewhere.
"""

from typing import TYPE_CHECKING

from lem.app.sessions import agents
from lem.ports.terminal import Unreadable
from lem.records.base import Frozen, Moment
from lem.records.open_lines import LineKind
from lem.store import open_lines

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.ports.terminal import Held, Terminal
    from lem.records.open_lines import OpenLine, PaneLines

# Each session of every window by its id in capitals, or None when agterm gave no list.
type Sessions = Mapping[str, Held] | None


class LineWaits(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """One line of an open that waits for the owner, as `lem waiting` lists it: the agterm
    session that asks it, the pane's stable token, the session's name (as agterm names it now,
    else as the record keeps it, else its id), the line's kind, its request (the slug, or the
    ticket of an ask), the name an order line asks about, the line as the session asked it, its
    short words, and the moment it was written."""

    session: str
    pane: str
    name: str
    kind: LineKind
    request: str
    order: str | None
    line: str
    short: str
    at: Moment

    def said(self) -> str:
        """The request and the short words, as a row says them: "SLUG: here or new?"."""
        return f"{self.request}: {self.short}"


class Lines(Frozen, frozen=True, kw_only=True):
    """The lines that wait, oldest first, and a warning for each file that does not read."""

    waiting: tuple[LineWaits, ...] = ()
    unread: tuple[str, ...] = ()


def keyed(found: tuple[Held, ...]) -> dict[str, Held]:
    """The sessions of a read of every window, `found`, by their ids in capitals."""
    return {one.id.upper(): one for one in found}


def sessions_of(terminal: Terminal) -> Sessions:
    """Each session of every window of this Mac by its id in capitals, with its name and the
    programs of its panes by their tokens; None when agterm gives no list."""
    found = terminal.held()
    if isinstance(found, Unreadable):
        return None
    return keyed(found)


def name_of(pane: PaneLines, sessions: Sessions) -> str | None:
    """The name the rows of the pane `pane` give its session while its lines show, None while
    they do not: agterm's name when it lists the session, else the record's, else the id."""
    kept = pane.name or pane.session
    if sessions is None:
        return kept
    held = sessions.get(pane.session.upper())
    if held is None or pane.pane not in held.tokens:
        return None
    if agents.agent_runs(held.tokens[pane.pane]) is not True:
        return None
    return held.name or kept


def waits_of(pane: PaneLines, line: OpenLine, name: str) -> LineWaits:
    """The line `line` of the pane `pane`, named by its session's `name`."""
    return LineWaits(
        session=pane.session,
        pane=pane.pane,
        name=name,
        kind=line.kind,
        request=line.request,
        order=line.order,
        line=line.line,
        short=line.short(),
        at=line.at,
    )


def waiting(panes: tuple[PaneLines, ...], sessions: Sessions) -> tuple[LineWaits, ...]:
    """The lines of `panes` that show by the sessions `sessions`, oldest first."""
    found: list[LineWaits] = []
    for pane in panes:
        name = name_of(pane, sessions)
        if name is not None:
            found.extend(waits_of(pane, line, name) for line in pane.lines)
    return tuple(sorted(found, key=lambda one: one.at))


def looked(here: Here) -> Lines:
    """The lines that wait in the workspace of `here` now; the terminal is read only when a
    line is on record."""
    read = open_lines.every(here.where.state)
    if not read.panes:
        return Lines(unread=read.unread)
    sessions = sessions_of(here.ports.terminal)
    return Lines(waiting=waiting(read.panes, sessions), unread=read.unread)


def unjudged(state: Path) -> Lines:
    """Every line on record in the state folder `state`, each shown as when agterm gives no
    list, for a reader that reads no terminal."""
    read = open_lines.every(state)
    return Lines(waiting=waiting(read.panes, None), unread=read.unread)
