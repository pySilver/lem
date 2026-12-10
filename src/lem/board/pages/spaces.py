"""The machine's workspaces in the index and in the switcher on a workspace page.

A row of another machine carries when that machine last answered, and says that it is from
that answer once the answer is older than `OLD_AFTER`; the browser's clock moves the sign on
(`controllers/clock.js`), so it comes with no push, on a relayed board too.
"""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from lem.board.counts import Row
from lem.board.inputs import clock, switcher
from lem.board.inputs.parts import Chip
from lem.board.views.frame.counted import counted

if TYPE_CHECKING:
    from lem.board.counts import Rows
    from lem.board.inputs.text import Look
    from lem.board.views.world import World

# How old a joined computer's last answer may be before its rows say so, in seconds: the
# peers' look interval (5 s, `addons/peers/look.py`, `LIST_FRESH`), the limit of one look (4 s,
# `LIST_TIMEOUT`) and the watch's tick (1 s, `pages/observations.py`), so that a computer that
# answers each look never shows the sign; `tests/unit/board/pages/test_peer_rows.py` holds
# the sum.
OLD_AFTER = 10


def says(row: Row) -> str:
    """The workspace's counts, or the reason they could not be read; the queued part only
    when the row carries it, which a row of an older Lem does not."""
    if row.reachable is False:
        return f"Not reachable: {row.said}"
    if row.problem and row.waits is None:
        return row.problem
    queued = "" if row.queued is None else f" · {row.queued} queued"
    counts = (
        f"{row.waits} wait for you · {row.building} building{queued}"
        f" · {row.checks} in checks and review"
    )
    return f"{counts} · {row.problem}" if row.problem else counts


def look(row: Row) -> Look | None:
    """The owner's color when something waits, the color of trouble when the counts are missing."""
    if row.waits:
        return "you"
    if row.reachable is False or (row.problem and row.waits is None):
        return "bad"
    return None


def answer_of(row: Row, now: datetime) -> switcher.Answer | None:
    """When the row's machine last answered, at the page's moment `now`; none for a row with
    no answer, as this board's own rows are."""
    if row.answered is None:
        return None
    moment = datetime.fromtimestamp(row.answered / 1000, UTC)
    old = (now - moment).total_seconds() > OLD_AFTER
    return switcher.Answer(
        when=clock.gone(moment, now), old_after=OLD_AFTER * 1000, old=old
    )


def index(
    rows: Rows, host: str, *, now: datetime, problem: str | None = None
) -> switcher.Workspaces:
    """The index at the moment `now`, with workspaces that wait for the owner first. With two
    or more machines, each box names its machine, under which the page groups it, and its
    workspace alone."""
    joined = any(row.host != host for row in rows)
    boxes = tuple(
        switcher.Box(
            id=row.url or row.host,
            name=(row.name or row.host) if joined else row.name,
            host=row.host if joined else None,
            path=row.path,
            href=None if row.reachable is False else row.url,
            waits=bool(row.waits),
            chips=(Chip(label=says(row), look=look(row)),),
            answer=answer_of(row, now),
        )
        for row in rows
    )
    return switcher.Workspaces(
        host=host, ask=problem or "Select a workspace.", boxes=boxes
    )


def menu(
    rows: Rows, current: str, host: str, *, now: datetime, joined: bool = False
) -> switcher.Switcher | None:
    """The switcher at the moment `now`, when the board has another workspace or machine."""
    joined = joined or any(row.host != host for row in rows)
    if len(rows) <= 1:
        return (
            switcher.Switcher(name=current, host=host, title=f"{host}/{current}")
            if joined
            else None
        )
    spaces = tuple(
        switcher.Space(
            id=row.url or row.host,
            host=row.host if joined else None,
            reachable=row.reachable is not False,
            name=row.name,
            path=row.path,
            href=row.url,
            here=(row.name, row.host) == (current, host),
            says=says(row),
            waits=bool(row.waits),
            answer=answer_of(row, now),
        )
        for row in rows
    )
    waiting = sum(space.waits for space in spaces if not space.here)
    group = switcher.Group(head="Workspaces", spaces=spaces)
    return switcher.Switcher(
        name=current,
        host=host if joined else None,
        title="Workspaces",
        groups=(group,),
        waiting=waiting,
        waiting_title=waiting_title(waiting),
        menu="Workspaces",
        every="All workspaces",
    )


def current(world: World) -> Row:
    """The current workspace counts from the records used for its sidebar."""
    found = counted(world)
    building = found.count("build", "building")
    checks = found.count("checks")
    viewer = world.viewer
    return Row(
        name=viewer.workspace,
        path=world.place.path,
        host=viewer.host,
        url=f"{viewer.base}/",
        waits=found.waits,
        building=building,
        queued=found.queued,
        checks=checks,
        running=building + checks,
    )


def waiting_title(waiting: int) -> str | None:
    """The hover of the switcher's count: in how many other workspaces something waits."""
    if not waiting:
        return None
    elsewhere = "one other workspace" if waiting == 1 else f"{waiting} other workspaces"
    return f"In {elsewhere} something waits for you"
