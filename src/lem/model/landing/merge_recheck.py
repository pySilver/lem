"""An approval on a moved base waits for checks on the rebased change."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import plan
from lem.model.landing import checks_red, front_stop, merge_approval_given, polish
from lem.records.journal.landing import CheckEnd
from lem.records.journal.merge import LandAgain
from lem.records.landing.merge import Refused

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.checks import Checked
    from lem.records.landing.record import Landing
    from lem.records.record import Record

# The status of a task whose approval may hold the front while its run on the moved base goes on.
RECHECK = "landing"
# The outcomes of a run that take an approved task out of the line until its builder's fix
# (`red`): a round that held one is no recheck that ended green.
FAILED = frozenset(("red", "refused"))
# The codes of a refused run that fail a recheck as a red one does: the criteria's check after
# the commands, a test of the criteria the base broke, which the landing's repair builder
# repairs, and a criterion reworded with no record, which the checks refuse before them.
CRITERIA_CODES = frozenset((checks_red.CODE, polish.BASE_BROKE, plan.CODE))


def moved(landing: Landing | None, base: str) -> bool:
    """The base commit has changed since the last run of the checks."""
    checked = landing.checked if landing else None
    return checked is not None and checked.base != base


def priority(record: Record, base: str | None) -> bool:
    """Sort a passed run on the current base ahead of work that needs new checks."""
    checked = record.landing.checked if record.landing else None
    return checked is None or checked.outcome != "passed" or checked.base != base


def refusal(record: Record, world: World) -> Refusal | None:
    """Why an approved merge may not use checks from another base commit."""
    if not moved(record.landing, world.base):
        return None
    slug = record.task.slug
    return Refusal(
        "base",
        "the base moved after the checks ran: the approved change needs checks on its new base",
        f"lem land next {slug} names the steps to rebase and check it",
    )


def repair(landing: Landing) -> bool:
    """Whether a failed recheck keeps this approval out of the merge line: the approval on
    record (`merge_approval_given.given`), which a red run does not clear, and the red run's
    refusal."""
    refused = landing.refused
    return (
        merge_approval_given.given(landing) is not None
        and refused is not None
        and (refused.source, refused.kind, refused.by) == ("lem", "rule", "owner")
    )


def red(
    landing: Landing, run: Checked, end: CheckEnd, *, code: str | None = None
) -> Refused | None:
    """Record that red checks prevented the approved merge, until the next proposal; a run
    refused for its criteria counts as red."""
    proposed = landing.proposed
    failed = run.outcome == "red" or (
        run.outcome == "refused" and code in CRITERIA_CODES
    )
    if merge_approval_given.given(landing) is None or proposed is None or not failed:
        return None
    if proposed.base == run.base and not repair(landing):
        return None
    return Refused(
        tip=run.tip,
        source="lem",
        kind="rule",
        by="owner",
        line=end.say,
        at=end.at,
    )


def rechecks(record: Record, since: Moment | None = None) -> bool:
    """Whether this task, whose authority holds its place in the line since `since` (the
    owner's approval on record when no moment is given), is in its run on the moved base, or
    open after it: in its `landing`, or open after a round that began after that moment and
    held no failed run and no stop line of the server's run that takes the task out of the
    front (`front_stop.held_in`). The repaired task's round held its red run or its stop, so
    its fix ranks by its authority alone."""
    landing = record.landing
    if record.task.status == RECHECK:
        return True
    if since is None and landing is not None:
        standing = merge_approval_given.given(landing)
        since = None if standing is None else standing.at
    if landing is None or since is None:
        return False
    began = next(
        (
            entry.at
            for entry in reversed(record.journal)
            if isinstance(entry, LandAgain) and entry.round == landing.round
        ),
        None,
    )
    if began is None or began <= since:
        return False
    failed = any(
        isinstance(entry, CheckEnd) and entry.at >= began and entry.outcome in FAILED
        for entry in record.journal
    )
    return not failed and not front_stop.held_in(record, began)
