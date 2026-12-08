"""The explainer page of a stop for the owner: a breaker, or a plan to read (task 3 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`, criterion 3).

`lem decisions breaker` and `lem task plan-waits` take `--explainer NAME`, the name `lem task
explainer` printed, and refuse a stop with no page, a name of another kind, or one whose file is
not in the task's folder (`unnamed`, `refused`). The record names the page it accepted: the
`Breaker` decision, or the `OwnerHold` of the plan's wait. A plan that waits keeps the first page it
accepted: the same name again is no change, and another is refused (`taken`; decision 21 of the
plan), so the record and the message that went name one page.

When the skill that makes the page is not where Claude Code reads it, the lead cannot make it,
and a bare refusal would leave the stop on no record that a fresh lead reads: the command writes
the `Blocked` hold instead (`block`, `held`), whose fix is `lem doctor` and the owner's go on.
"""

from types import MappingProxyType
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
# The stop's page in words, for its refusal and its block.
PAGES = MappingProxyType(
    {"breaker": "the page of the breaker's stop", "plan": "the page of the plan's read"}
)
# What the lead does after the owner's go on lifts the block.
AFTER = MappingProxyType(
    {
        "breaker": "the lead makes the page and trips the breaker again, from handoff.md",
        "plan": "the lead makes the page and runs lem task plan-waits again",
    }
)
FIX = (
    "make the page with the skill plannotator-visual-explainer, keep it with lem task "
    "explainer {slug} --kind {kind} --page HTML --markdown MD, and run this again with "
    "--explainer NAME, the name that command prints"
)


def unnamed(slug: str, kind: Stop) -> Refusal:
    """The refusal of the stop `kind` of the task `slug` that names no page."""
    why = f"{PAGES[kind]} of {slug} names no explainer page"
    return Refusal(CODE, why, FIX.format(slug=slug, kind=kind))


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
    """The refusal of the page `name` for a plan that waits already on another page, or None:
    the hold `hold` keeps the first page it accepted, and a hold of the release before, which
    names none, keeps its message as that release sent it."""
    if not isinstance(hold, OwnerHold) or hold.explainer == name:
        return None
    on_record = hold.explainer
    if on_record is None:
        since = hold.since.strftime("%Y-%m-%d %H:%M")
        why = (
            f"the plan waits since {since} UTC with no explainer page, as "
            f"the release before put it, and its message went without one; {name} goes with "
            "no message"
        )
        fix = "leave it: the owner answers the message that went"
    else:
        why = (
            f"the plan waits on its explainer page {explainers.relative(on_record)} already, "
            f"and its message went with that page; {name} goes with no message"
        )
        fix = (
            f"run this again with --explainer {on_record}, the page his message carries"
        )
    return Refusal(TAKEN, why, fix)


def block(slug: str, kind: Stop, status: Status, now: Moment) -> Blocked:
    """The block of the stop `kind` of the task `slug`, in `status`, whose page cannot be made
    because the skill is not installed."""
    command = f'lem task move {slug} {status} --line "go on"'
    return Blocked(
        why=f"{PAGES[kind]} cannot be made: the skill {SKILL} is not installed",
        fix=(
            f"run lem doctor, which names its install line; then, on the owner's go on, "
            f"{command} clears the hold, and {AFTER[kind]}"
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
