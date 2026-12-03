"""Poll the Inbox beside the board's other duties, at its own interval."""

from typing import TYPE_CHECKING

from lem.addons.inbox import workspace
from lem.kernel import clock
from lem.kernel.errors import Fault, Refusal
from lem.records.base import Frozen
from lem.store.places import Workspace

if TYPE_CHECKING:
    from collections.abc import Callable


type Targets = Callable[[], tuple[Target, ...]]
type Report = Callable[[str, str | None], None]

# The Inbox poll interval on main, 2026-11-25.
INTERVAL = 10


class Target(Frozen, frozen=True, kw_only=True):
    """A real workspace and its address on the board's tailnet door, None while the door is
    closed: the board's own address is the Mac's, which the owner's phone cannot open."""

    where: Workspace
    url: str | None
    name: str | None = None


def cycle(targets: Targets, report: Report) -> None:
    """One failure does not keep another workspace from its Inbox."""
    try:
        listed = targets()
    except (Fault, Refusal, OSError) as error:
        report("*", str(error))
        return
    report("*", None)
    now = clock.now()
    for target in listed:
        name = target.name or target.where.checkout.name
        try:
            saved = workspace.tick(target.where, now, target.url)
        except (Fault, Refusal, OSError) as error:
            report(name, str(error))
        else:
            report(name, saved.problem)
