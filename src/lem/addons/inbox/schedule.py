"""Poll the Inbox beside the board's other duties, at its own interval."""

from typing import TYPE_CHECKING

from lem.addons.inbox import week, workspace
from lem.kernel import clock
from lem.kernel.errors import Fault, Refusal
from lem.records.base import Frozen
from lem.store.places import Workspace

if TYPE_CHECKING:
    from collections.abc import Callable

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


def cycle(targets: Targets, report: Report) -> None:
    """One failure does not keep another workspace from its Inbox. The look's moment is the
    kernel's clock, and the weekly digest reads it in the machine's local time."""
    try:
        listed = targets()
    except (Fault, Refusal, OSError) as error:
        report("*", str(error))
        return
    report("*", None)
    now = clock.now()
    for target in listed:
        name = target.name or target.where.checkout.name
        report(name, problem_of(target, now))


def problem_of(target: Target, now: Moment) -> str | None:
    """The look's problem at one workspace, or None when it had none."""
    local = week.Local(host=target.host, at=now.astimezone())
    try:
        saved = workspace.tick(target.where, now, target.url, local=local)
    except (Fault, Refusal, OSError) as error:
        return str(error)
    return saved.problem
