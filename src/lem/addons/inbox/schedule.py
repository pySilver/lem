"""Poll the Inbox beside the board's other duties, at its own interval: each workspace of the
machine's list, then Lem's home folder, for the owner's picks on the scan's review
(`home_picks.py`)."""

import logging
from typing import TYPE_CHECKING

from lem.addons.inbox import home_picks, workspace
from lem.addons.inbox.away_read import Away
from lem.board.duties import seams
from lem.kernel import clock
from lem.kernel.errors import Fault, Refusal
from lem.records.base import Frozen
from lem.store.places import Workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.mac import Mac
    from lem.records.base import Moment


type Targets = Callable[[], tuple[Target, ...]]
type Report = Callable[[str, str | None], None]

# The Inbox poll interval on main, 2026-11-25.
INTERVAL = 10
# The name of the home look's problem line: no workspace's name, which holds no `~`
# (`board/workspaces.OTHER`).
HOME = "~"
# The errors of a look that are its problem line only: any other is a defect of Lem, whose
# traceback the server's log keeps (`cycle`).
EXPECTED = (Fault, Refusal, OSError)
LOGGER = logging.getLogger(__name__)


class Target(Frozen, frozen=True, kw_only=True):
    """A real workspace and its address on the board's tailnet door, None while the door is
    closed: the board's own address is the Mac's, which the owner's phone cannot open."""

    where: Workspace
    url: str | None
    name: str | None = None


def cycle(
    targets: Targets, report: Report, *, mac: Mac, home: Path | None = None
) -> None:
    """One failure does not keep another workspace from its Inbox. The look's moment is the
    kernel's clock, and the owner's notes read its day in the machine's local time; the Mac `mac`
    is read once for the pass, at the first workspace that needs it (`away_read.py`). After the
    workspaces, one look of Lem's home folder `home` takes the owner's picks on the scan's
    review, with its own problem line, `HOME`; a caller with no home folder gives None, and
    the pass has no such look.

    Last, the first error of a look that is not `EXPECTED` goes up unchanged, after it was its
    workspace's line, or the home look's: the server's loop (`board/turns.py`, `kept_up`) logs
    its traceback."""
    try:
        listed = targets()
    except (Fault, Refusal, OSError) as error:
        report("*", str(error))
        return
    report("*", None)
    now = clock.now()
    away = Away(mac=mac, now=now)
    unexpected: list[Exception] = []
    for target in listed:
        report(
            target.name or target.where.checkout.name,
            problem_of(target, now, away, unexpected),
        )
    if home is not None:
        report(HOME, home_problem(home, now, unexpected))
    if unexpected:
        raise unexpected[0]


def problem_of(
    target: Target, now: Moment, away: Away, unexpected: list[Exception]
) -> str | None:
    """The look's problem at one workspace, or None when it had none. Any failure of the look
    is that workspace's problem line, so that the next workspace is still looked at, as the
    duties' runner keeps each duty's failure apart (`board/duties/seams.py`, `attempt`); one
    that is not `EXPECTED` goes into `unexpected` too, for `cycle` to raise."""
    try:
        saved = workspace.tick(target.where, now, target.url, away=away)
    except Exception as error:
        # At debug level, which the server's log does not show: an error that is not
        # `EXPECTED` reaches that log through `cycle`, as `seams.traced` does for a duty's.
        LOGGER.debug("One workspace's look at the Inbox failed", exc_info=True)
        if not isinstance(error, EXPECTED):
            unexpected.append(error)
        return seams.said_of(error)
    return saved.problem


def home_problem(home: Path, now: Moment, unexpected: list[Exception]) -> str | None:
    """The home look's problem, or None when it had none: the owner's picks on the scan's
    review of Lem's home folder `home`, as picks of the machine's local day of `now`. A failure
    that is not `EXPECTED` goes into `unexpected` too, for `cycle` to raise, as a workspace's
    does (`problem_of`)."""
    try:
        return home_picks.step(home, now.astimezone().date())
    except Exception as error:
        # At debug level, as `problem_of` says one: `cycle` raises an error that is not
        # `EXPECTED`, and the server's log takes its traceback there.
        LOGGER.debug("The home look at the Inbox failed", exc_info=True)
        if not isinstance(error, EXPECTED):
            unexpected.append(error)
        return seams.said_of(error)
