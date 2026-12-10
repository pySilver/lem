"""Poll the Inbox beside the board's other duties, at its own interval."""

from typing import TYPE_CHECKING

from lem.addons.inbox import week, workspace
from lem.addons.inbox.away_read import Away
from lem.kernel import clock
from lem.kernel.errors import Fault, Refusal
from lem.records.base import Frozen
from lem.store.places import Workspace

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.ports.mac import Mac
    from lem.records.base import Moment


type Targets = Callable[[], tuple[Target, ...]]
type Report = Callable[[str, str | None], None]

# The Inbox poll interval on main, 2026-11-25.
INTERVAL = 10


class Target(Frozen, frozen=True, kw_only=True):
    """A real workspace and its address on the board's tailnet door, None while the door is
    closed: the board's own address is the Mac's, which the owner's phone cannot open; and the
    machine's name in the board's addresses (`Facts.host`), which the weekly digest's subject
    names."""

    where: Workspace
    url: str | None
    host: str
    name: str | None = None


def cycle(targets: Targets, report: Report, *, mac: Mac) -> None:
    """One failure does not keep another workspace from its Inbox. The look's moment is the
    kernel's clock, and the weekly digest reads it in the machine's local time; the Mac `mac`
    is read once for the pass, at the first workspace that needs it (`away_read.py`)."""
    try:
        listed = targets()
    except (Fault, Refusal, OSError) as error:
        report("*", str(error))
        return
    report("*", None)
    now = clock.now()
    away = Away(mac=mac, now=now)
    for target in listed:
        problem = problem_of(target, now, away)
        report(target.name or target.where.checkout.name, problem)


def problem_of(target: Target, now: Moment, away: Away) -> str | None:
    """The look's problem at one workspace, or None when it had none."""
    local = week.Local(host=target.host, at=now.astimezone())
    try:
        saved = workspace.tick(target.where, now, target.url, local=local, away=away)
    except (Fault, Refusal, OSError) as error:
        return str(error)
    return saved.problem
