"""What a request of a page says of who asks, for the page's `Viewer` (`board/inputs/layout.py`):
the board's own state from its one cookie, whether the page is for this Mac, whether it may act,
and whether it is the Hotwire Native app (`serve.prefs_of` and `board_pages.Ctx` on `main`).

The cookie `lem_board` holds the folded columns, the folded sidebar and its width, the panel's
width and whether it is expanded, whether a task's header shows its details on a phone, and the
backlog's groups the owner opened or folded (`bl`, each group's key with `true` for open), as
JSON; a cookie that does not read, or is nested past what Python reads, is no preference. A cookie
of 0.4.25, which has no sidebar's width and no groups, reads as the usual width and each group as
it opens first.
"""

import re
from http.cookies import CookieError, SimpleCookie
from typing import TYPE_CHECKING
from urllib.parse import unquote

import msgspec

from lem.board import listener

if TYPE_CHECKING:
    from starlette.requests import HTTPConnection

COOKIE = "lem_board"
# The panel's widths a dragged width may take, in px: a guess at what any screen and any panel
# holds (`serve.PANEL_WIDTHS` on `main`).
NARROWEST = 300
WIDEST = 4000
# The sidebar's widths a dragged width may take, in px: the owner's limits
# (board-quirks-copy-mark-and-spacing, criterion 4), the same as `splitter.js` holds a drag to.
SIDE_NARROWEST = 168
SIDE_WIDEST = 320
# A request relayed by a joined board, and its mark of a page the owner reads on that board's
# Mac, where his agterm runs (`addons/peers/requests.py`).
HOP = "Lem-Hop"
HERE = "Lem-Agterm"
NATIVE = re.compile(r"\b(Turbo|Hotwire) Native\b")
# The columns a fold may name (`board_model.LANE` on `main`).
COLUMNS = ("you", "build", "checks", "done")
# The backlog's groups the owner may open or fold, by their keys (`views/backlog/groups.py`). A
# cookie that names a key outside them (`reviewer`, the group of an older release) reads as one
# that does not name it.
SHELVES = ("yes", "later", "unset", "no")


class Prefs(msgspec.Struct, frozen=True, kw_only=True):
    """The board's own state, as the cookie holds it, each part checked."""

    folded: tuple[str, ...] = ()
    rail: bool = False
    pw: int | None = None
    full: bool = False
    head: bool = False
    sw: int | None = None
    opened: tuple[str, ...] = ()
    shut: tuple[str, ...] = ()


class Asker(msgspec.Struct, frozen=True, kw_only=True):
    """Who asks for a page: whether it is for a Mac with the owner's agterm (the jump to a
    session: this Mac, or the Mac of the joined board that relays it), whether a joined board
    relays it, whether it came straight through the tailnet door (where a click opens a session
    a task lacks, at the Mac), whether it is the Hotwire Native app, and the cookie."""

    local: bool
    relayed: bool = False
    door: bool = False
    native: bool
    prefs: Prefs


def checked(given: object) -> Prefs:
    """The parts of the cookie's JSON that hold, each dropped that does not."""
    if not isinstance(given, dict):
        return Prefs()
    folded = given.get("folded")
    shelves = given.get("bl")
    told = shelves if isinstance(shelves, dict) else {}
    return Prefs(
        folded=tuple(one for one in folded if one in COLUMNS)
        if isinstance(folded, list)
        else (),
        rail=given.get("rail") is True,
        pw=width_of(given.get("pw"), NARROWEST, WIDEST),
        full=given.get("full") is True,
        head=given.get("head") is True,
        sw=width_of(given.get("sw"), SIDE_NARROWEST, SIDE_WIDEST),
        opened=tuple(key for key in SHELVES if told.get(key) is True),
        shut=tuple(key for key in SHELVES if told.get(key) is False),
    )


def width_of(given: object, narrowest: int, widest: int) -> int | None:
    """A width in px the cookie gives, when it is a whole number from `narrowest` to
    `widest`."""
    if isinstance(given, bool) or not isinstance(given, int):
        return None
    return given if narrowest <= given <= widest else None


def prefs_of(header: str | None) -> Prefs:
    """The board's own state from the request's `Cookie`; none when it does not read."""
    try:
        jar = SimpleCookie(header or "")
    except CookieError:
        return Prefs()
    morsel = jar.get(COOKIE)
    if morsel is None:
        return Prefs()
    try:
        given = msgspec.json.decode(unquote(morsel.value))
    except msgspec.DecodeError, RecursionError:
        return Prefs()
    return checked(given)


def asker_of(request: HTTPConnection) -> Asker:
    """Who asks for the page of `request`: a page relayed by a joined board is for the Mac of
    that board when it says so, and opens no session here."""
    door = listener.at_door(request)
    direct = HOP not in request.headers
    local = direct and not door and listener.from_here(request)
    jumps = local or (not direct and request.headers.get(HERE) == "1")
    agent = request.headers.get("user-agent", "")
    return Asker(
        local=jumps,
        relayed=not direct,
        door=direct and door,
        native=bool(NATIVE.search(agent)),
        prefs=prefs_of(request.headers.get("cookie")),
    )
