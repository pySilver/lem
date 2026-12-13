"""The lines of an open that wait for the owner, as the caller's pane writes and takes them off
(`docs/plans/2026-12-13-shape-question-waits-on-the-board.md`, task 1; the record is
`records/open_lines.py`, its file `store/open_lines.py`).

The pane is the caller's: the agterm session the command runs in (`Here.caller`) and the pane's
stable token, `AGTERM_PANE_ID`. A caller in no agterm session, or in a pane with no token, writes
no line and takes none off: there is no session to link to and none whose end could take the row
off, and no key that keeps one pane's line from another's. `lem session place` and `lem session
line` say so with `recorded`.

`lem session place` writes its line in place of every line of the pane (`placed`);
`lem session line` writes the order line and the ask in his words beside the lines of the same
step, taking off the lines of the earlier steps (`written`), or takes lines off (`taken_off`);
`lem task open` removes the pane's file once the task's record is made (`opened`). Each write
reads the session's name from the terminal's list, as `opening_here.py` reads the caller's name,
and keeps the name it had when the list does not give one.
"""

from typing import TYPE_CHECKING

from msgspec import structs

from lem.adapters.terminal_agterm import CALLERS
from lem.kernel import clock
from lem.ports.terminal import Unreadable
from lem.records.base import Frozen
from lem.records.open_lines import OpenLine, PaneLines
from lem.store import open_lines

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.app.sessions.here import Here
    from lem.records.open_lines import LineOf

# A pane: the agterm session's id and the pane's stable token.
type Key = tuple[str, str]
PANE_ID = "AGTERM_PANE_ID"
# The lines each kind asks, as the session asks them.
ORDER = "Which task is {order}? Name the task, or say no order."
ASK = (
    "This project has no tracker, so Lem cannot read {ticket}: what is the ask, in your "
    "words?"
)


class Lined(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What `lem session line` prints: the line the session asks, None when it takes lines
    off, and whether the act is on record for the caller's pane: false for a caller in no
    agterm session or in a pane with no stable token."""

    line: str | None
    recorded: bool


def pane_of(session: str | None, environ: Mapping[str, str]) -> Key | None:
    """The caller's session and pane token, None when either is not known or names no file."""
    token = environ.get(PANE_ID, "").strip()
    named = (session or "").strip()
    return (named, token) if open_lines.keyed(named, token) else None


def name_of(here: Here, session: str) -> str | None:
    """The session's name as the terminal lists it now, None when it gives no list or does not
    list the session."""
    listed = here.ports.terminal.sessions()
    if isinstance(listed, Unreadable):
        return None
    for pane in listed:
        if pane.id.upper() == session.upper():
            return pane.name
    return None


def kept_lines(here: Here, key: Key) -> PaneLines:
    """The lines on record for the pane `key`, none when it has no file that reads, with the
    session's name as the terminal lists it now, else the name kept."""
    session, pane = key
    old = open_lines.read(here.where.state, session, pane)
    found = PaneLines(session=session, pane=pane) if old is None else old
    named = name_of(here, session)
    return found if named is None else structs.replace(found, name=named)


def placed(here: Here, slug: str, line: str, environ: Mapping[str, str]) -> bool:
    """Write the line of where the shape of `slug` runs, in place of every line of the
    caller's pane; whether it is on record."""
    key = pane_of(here.caller, environ)
    if key is None:
        return False
    asked = OpenLine(kind="place", request=slug, line=line, at=clock.now())
    open_lines.write(
        here.where.state, structs.replace(kept_lines(here, key), lines=(asked,))
    )
    return True


def line_of(which: LineOf) -> str:
    """The line the session asks for `which`: an order line or the ask in his words."""
    if which.kind == "order":
        return ORDER.format(order=which.order)
    return ASK.format(ticket=which.request)


def written(here: Here, which: LineOf, environ: Mapping[str, str]) -> Lined:
    """Write the line `which` names for the caller's pane, beside the lines of its step and
    of later steps; the line, and whether it is on record."""
    line = line_of(which)
    key = pane_of(here.caller, environ)
    if key is None:
        return Lined(line=line, recorded=False)
    new = which.asked(line, clock.now())
    open_lines.write(here.where.state, kept_lines(here, key).added(new))
    return Lined(line=line, recorded=True)


def taken_off(here: Here, which: LineOf | None, environ: Mapping[str, str]) -> Lined:
    """Take the line `which` names off the caller's pane, or every line of the pane for
    None; whether the pane is known."""
    key = pane_of(here.caller, environ)
    if key is None:
        return Lined(line=None, recorded=False)
    state = here.where.state
    old = open_lines.read(state, *key)
    if which is None or old is None:
        open_lines.remove(state, *key)
    else:
        open_lines.write(state, old.without(which))
    return Lined(line=None, recorded=True)


def opened(state: Path, environ: Mapping[str, str]) -> bool:
    """Remove the lines of the caller's pane, by `AGTERM_SESSION_ID` (or its older name, as
    the terminal reads the caller) and `AGTERM_PANE_ID`, once the open's record is made;
    whether there were any."""
    named = (environ.get(name, "") for name in CALLERS)
    key = pane_of(next((one for one in named if one), None), environ)
    if key is None:
        return False
    return open_lines.remove(state, *key)
