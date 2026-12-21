"""The approval of the criteria and each change of an approved criterion during the build, on
the card of the criteria. A change says that the pull request is not green for it exactly when
green counts it (`green.counted`); each other change says why it is no cause of not green: his
No put it back, first of all, then the owner approved it afterwards, it puts back the change he
said No to, his Yes confirmed it, or his help made it."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs.clock import stamp
from lem.board.inputs.parts import Row
from lem.board.views.criteria.heads import APPROVED
from lem.board.views.criteria.terms import BY_WHOM
from lem.model.asks import change_answer
from lem.model.decisions.changes import changes_of
from lem.model.landing import green, green_words
from lem.model.task import learned_criteria

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.board.views.world import Seen, World
    from lem.model.decisions.changes import Past
    from lem.records.approvals import Approval
    from lem.records.decisions import CriterionChanged
    from lem.records.record import Record

STANDARD = (
    "You may still ask for the standard track in the task’s session: then the personas "
    "read it, and your approval replaces this one."
)
FROZEN = (
    "The whole request was written, and nobody was confused: the build started, and you "
    "can still stop it or change a criterion."
)
ICONS = MappingProxyType({"owner": "check", "read": "users"})
HOW = MappingProxyType(
    {"changed": "changed", "added": "was added", "removed": "was removed"}
)
SAID = MappingProxyType({"lem": STANDARD, "read": FROZEN})
# What a change's row says of the pull request: not green for it, or why it is no cause.
NOT_GREEN = "the pull request is not green for it"
YOURS = "it is yours, and no cause of not green"
BACK = "You said No, and Lem put it back: no cause of not green"
PUTS_BACK = "It puts back the change you said No to: no cause of not green"


def subs_of(approval: Approval) -> tuple[str, ...]:
    """The lines under the approval: what the fast track and a frozen read still allow, the
    load it approved, and its number with the one it replaces."""
    said = SAID.get(approval.by)
    lines = [said] if said else []
    if approval.load:
        lines.append(f"the load: {approval.load}")
    replaces = approval.replaces
    if approval.number > 1 or replaces is not None:
        tail = "" if replaces is None else f"; it replaces approval {replaces}"
        lines.append(f"approval {approval.number}{tail}")
    return tuple(lines)


def approval_row(world: World, seen: Seen) -> Row | None:
    """The newest approval: who gave it, and whether the personas' read was in before it."""
    criteria = seen.record.task.criteria
    if not criteria.approvals:
        return None
    approval = criteria.approvals[-1]
    read = criteria.reads[-1] if criteria.reads else None
    after = ""
    if read is not None and approval.by == "owner":
        before = read.started < approval.at
        after = (
            "after the personas’ read" if before else "before the personas’ read was in"
        )
    return Row(
        id="crit-approved",
        look="done" if approval.by == "owner" else "quiet",
        icon=ICONS.get(approval.by, "user"),
        head=APPROVED[approval.by],
        text=after or None,
        subs=subs_of(approval),
        time=stamp(approval.at, world.clock.now, world.clock.zone),
        approved=approval.by,
    )


def change_row(world: World, change: CriterionChanged, settled: str | None) -> Row:
    """A change of an approved criterion during the build: why it is no cause of not green,
    `settled`, or None when the pull request is not green for it (`green.counted`)."""
    no_cause = settled is not None
    how = HOW[change.how]
    said = {
        "changed": f"was “{change.was}”, now “{change.now}”",
        "added": f"“{change.now}”",
        "removed": f"was “{change.was}”",
    }
    return Row(
        id=f"crit-change-{change.id}",
        look="done" if no_cause else "you",
        icon="check" if no_cause else "triangle-exclamation",
        head=f"Criterion {change.criterion} {how} during the build",
        subs=(said[change.how], why_of(change, settled)),
        time=stamp(change.at, world.clock.now, world.clock.zone),
    )


def why_of(change: CriterionChanged, settled: str | None) -> str:
    """Why the criterion changed, who changed it, and whether the pull request is not green
    for it."""
    who, took = who_of(change), settled or NOT_GREEN
    return f"{change.why} · {who} · {took}"


def who_of(change: CriterionChanged) -> str:
    """Who changed the criterion: a decision, or the agent or the personas with their
    words."""
    if change.decision is not None:
        return f"after decision {change.decision}"
    by = BY_WHOM[change.by or "lead"]
    return f"by {by}: {change.said}" if change.said else f"by {by}"


def took_of(record: Record, past: Past, backs: Mapping[int, CriterionChanged]) -> str:
    """Why a change that green leaves out is no cause of not green: his No put it back, before
    an approval of his after it; his approval took it over; it puts back what he refused; or it
    is his, by his Yes or his help on a breaker. `backs` is each change his No put back, with
    its change back (`change_answer.backs_of`), so the refusal is the exact pair, not a text."""
    change, his = past.change, past.taken_over_by
    if change.id in backs:
        return BACK
    if his is not None:
        return f"Approved by you afterwards (approval {his}): {YOURS}"
    if any(back.id == change.id for back in backs.values()):
        return PUTS_BACK
    if learned_criteria.confirmed(record.task, change):
        return f"Confirmed by your Yes: {YOURS}"
    led = green_words.led(record, change)
    breaker = "" if led is None else f" {led.breaker}"
    return f"Made by your help on breaker{breaker}: {YOURS}"


def change_rows(world: World, seen: Seen) -> tuple[Row, ...]:
    """Each change of an approved criterion, in order, by green's own rule: not green for
    each change it counts (`green.counted`), and why not for each other."""
    record = seen.record
    counted = {one.id for one in green.counted(record)}
    backs = change_answer.backs_of(record.task)
    return tuple(
        change_row(
            world,
            past.change,
            None if past.change.id in counted else took_of(record, past, backs),
        )
        for past in changes_of(record.task).history
    )
