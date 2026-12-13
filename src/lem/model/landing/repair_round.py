"""The round of a repair after the front's run on a moved base stopped
(`docs/plans/2026-12-13-server-takes-the-front-of-the-merge-line.md`, criterion 8, task 4): a
red recheck's refusal of the owner's approved merge (`merge_recheck.repair`), or a stop line of
the server's run that took the task out of the front (`front_stop.out`: a conflict, a changed
tree, a red run), until the proposal after it.

A repair takes the newest base one time before its next run of the checks: until the round put
its tip on a base, or began a run of the checks, after the repair began, its run counts only on
origin's base as it is then (`moved_base.strict`). From that one look on (`taken`), the round
takes no move of the base while a passed run covers its tip, conflicting or not, and GitHub's
`BEHIND` asks none either: the next rebase comes with the front's run, when the task holds the
front again (`base.moved`); only a run of the checks that comes anyway (a move before the run
started, a new fix after a red run) goes onto origin's base as it is then. A resolution of a
conflict in that round is judged on the base its checks ran on, not on origin's base now
(`base_of`, `resolution.tip_carries`), since a later move is the front's run's, whose own proof
shows the same change.
"""

from typing import TYPE_CHECKING

from lem.model.landing import front_stop, merge_recheck
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment, Sha
    from lem.records.record import Record


def began(record: Record) -> Moment | None:
    """When the repair of this round began: the moment of the red recheck's refusal, or of
    the stop line that took the task out of the front, the newer of the two; None outside a
    repair."""
    landing = record.landing or Landing()
    refused = landing.refused if merge_recheck.repair(landing) else None
    line = front_stop.out(record)
    moments = [one.at for one in (refused, line) if one is not None]
    return max(moments) if moments else None


def taken(record: Record) -> bool:
    """Whether the repair's one look at the newest base is taken: since the repair began,
    `base` put the tip on a base, or a run of the checks began (a run's moment is its start,
    so the red run that started the repair is no such run)."""
    since = began(record)
    if since is None:
        return False
    landing = record.landing or Landing()
    based, checked = landing.based, landing.checked
    return (based is not None and based.at > since) or (
        checked is not None and checked.at > since
    )


def base_of(record: Record, world: World) -> Sha:
    """The base a resolution of the round is judged on: the base its checks ran on once the
    repair's one look at the newest base is taken, else origin's base as it is now."""
    checked = (record.landing or Landing()).checked
    if checked is not None and taken(record):
        return checked.base
    return world.base
