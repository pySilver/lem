"""An approval on a moved base waits for checks on the rebased change."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.criteria import plan
from lem.model.landing import checks_red
from lem.model.landing.world import Due
from lem.records.journal.landing import CheckEnd
from lem.records.journal.merge import LandAgain
from lem.records.landing.merge import Refused

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.checks import Checked
    from lem.records.landing.record import Landing
    from lem.records.record import Record

# The status of a task whose approval may hold the front while its run on the moved base goes on.
RECHECK = "landing"
# The outcomes of a run that take an approved task out of the line until its builder's fix
# (`red`): a round that held one is no recheck that ended green.
FAILED = frozenset(("red", "refused"))
# The codes of a refused run that fail a recheck as a red one does: the criteria's check after
# the commands, and a criterion reworded with no record, which the checks refuse before them.
CRITERIA_CODES = frozenset((checks_red.CODE, plan.CODE))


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


def due(landing: Landing, world: World) -> Due | None:
    """A standing approval on a moved base resumes through its landing steps."""
    if landing.standing is None or not moved(landing, world.base):
        return None
    return Due(step="start", why="the approval stands: rebase and run the checks again")


def repair(landing: Landing) -> bool:
    """Whether a failed recheck keeps this approval out of the merge line."""
    refused = landing.refused
    return (
        landing.standing is not None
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
    if landing.standing is None or proposed is None or not failed:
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


def rechecks(record: Record) -> bool:
    """Whether this approved task is in its run on the moved base, or open after it: in its
    `landing`, or open after a round that began after the owner's approval and held no failed
    run. The repaired task's round held its red run, so its fix ranks by its approval alone."""
    landing = record.landing
    if record.task.status == RECHECK:
        return True
    standing = landing.standing if landing else None
    if landing is None or standing is None:
        return False
    began = next(
        (
            entry.at
            for entry in reversed(record.journal)
            if isinstance(entry, LandAgain) and entry.round == landing.round
        ),
        None,
    )
    if began is None or began <= standing.at:
        return False
    return not any(
        isinstance(entry, CheckEnd) and entry.at >= began and entry.outcome in FAILED
        for entry in record.journal
    )
