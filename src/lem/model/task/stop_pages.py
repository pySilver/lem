"""The explainer page of a stop for the owner: a breaker, or a plan to read (task 3 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 3; task 2 of
`docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`, criteria 4 and 6).

`lem decisions breaker` and `lem task plan-waits` take `--explainer NAME`, the name `lem task
explainer` printed, and refuse a name of another kind, or one whose file is not in the task's
folder (`refused`). A breaker's stop needs its page and refuses a stop with none (`unnamed`); a
plan's wait goes with no page when none is named. The record names the page it accepted: the
`Breaker` decision, or the `OwnerHold` of the plan's wait. A plan that waits keeps the page it
took, or none: the same name again is no change, and another, or a first one on a wait with none,
is refused (`taken`; decision 21 of the plan of 2026-12-07, decision 3 of the plan of 2026-12-12),
so the record and the message that went name one page, or none.

When the skill that makes the breaker's page is not where Claude Code reads it, the lead cannot
make it, and a bare refusal would leave the stop on no record that a fresh lead reads: the command
writes the `Blocked` hold instead (`block`, `held`), whose fix is `lem doctor` and the owner's go
on.
"""

from typing import TYPE_CHECKING, Literal

from msgspec.structs import replace

from lem.kernel.errors import Refusal
from lem.model.asks import explaining
from lem.model.task import explainers
from lem.records.holds import Blocked, OwnerHold
from lem.records.journal.task import StateNoted

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.holds import Hold
    from lem.records.record import Record
    from lem.records.task import Status

type Stop = Literal["breaker", "plan"]

CODE = explaining.CODE
TAKEN = "explainer-taken"
SKILL = "plannotator-visual-explainer"
# The breaker's page in words, for its refusal and its block.
PAGE = "the page of the breaker's stop"
# What the lead does after the owner's go on lifts the block.
AFTER = "the lead makes the page and trips the breaker again, from handoff.md"
FIX = (
    "make the page with the skill plannotator-visual-explainer, keep it with lem task "
    "explainer {slug} --kind {kind} --page HTML --markdown MD, and run this again with "
    "--explainer NAME, the name that command prints"
)


def unnamed(slug: str) -> Refusal:
    """The refusal of the breaker's stop of the task `slug` that names no page."""
    why = f"{PAGE} of {slug} names no explainer page"
    return Refusal(CODE, why, FIX.format(slug=slug, kind="breaker"))


def refused(slug: str, kind: Stop, name: str, *, found: bool) -> Refusal | None:
    """Why the stop `kind` of the task `slug` may not take the page `name`, or None: a name of
    no page of that kind, or one whose file is not in the task's folder (`found` False)."""
    if not of_kind(name, kind):
        why = f"{name} is not the name of a page of the kind {kind}, as {kind}-N.html"
    elif not found:
        why = f"{explainers.relative(name)} is not in the task's folder of {slug}"
    else:
        return None
    return Refusal(CODE, why, FIX.format(slug=slug, kind=kind))


def of_kind(name: str, kind: Stop) -> bool:
    """Whether `name` is the file's name of a page of `kind`."""
    found = explainers.parsed(name)
    return found is not None and found[0] == kind


def taken(hold: Hold | None, name: str) -> Refusal | None:
    """The refusal of the page `name` for a plan that waits already, or None: the hold `hold`
    keeps the page it accepted, or none, since the message that went carries that page or none
    (decision 3 of `docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`)."""
    if not isinstance(hold, OwnerHold) or hold.explainer == name:
        return None
    on_record = hold.explainer
    if on_record is None:
        since = hold.since.strftime("%Y-%m-%d %H:%M")
        why = (
            f"the plan waits since {since} UTC with no explainer page, and its message went "
            f"without one; {name} goes with no message"
        )
        fix = (
            "leave the wait as it is: a page the owner asks for goes in the answer of his "
            "thread, attached"
        )
    else:
        why = (
            f"the plan waits on its explainer page {explainers.relative(on_record)} already, "
            f"and its message went with that page; {name} goes with no message"
        )
        fix = (
            f"run this again with --explainer {on_record}, the page his message carries"
        )
    return Refusal(TAKEN, why, fix)


def block(slug: str, status: Status, now: Moment) -> Blocked:
    """The block of the breaker's stop of the task `slug`, in `status`, whose page cannot be made
    because the skill is not installed."""
    command = f'lem task move {slug} {status} --line "go on"'
    return Blocked(
        why=f"{PAGE} cannot be made: the skill {SKILL} is not installed",
        fix=(
            f"run lem doctor, which names its install line; then, on the owner's go on, "
            f"{command} clears the hold, and {AFTER}"
        ),
        since=now,
    )


def held(record: Record, *, hold: Blocked) -> Record:
    """The record with the block `hold`, and the block in its journal."""
    task = record.task
    entry = StateNoted(
        at=hold.since,
        status=task.status,
        hold="blocked",
        line=hold.why,
    )
    journal = (*record.journal, entry)
    return replace(record, task=replace(task, hold=hold), journal=journal)


def said(slug: str, hold: Blocked) -> str:
    """The one line the session shows for the block `hold` of the task `slug`."""
    return f"{slug} is blocked: {hold.why}. Fix: {hold.fix}."
