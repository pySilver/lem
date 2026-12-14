"""The overview that opens the tab Criteria and decisions (criteria 1 and 7 of
`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`), made from the task's record when the
board draws the page, in the shared part of the three tabs (`inputs/task/glance.py`):

1. the verdict: a decision that waits for the owner first (a breaker that holds the task, his
   Yes or No on a criterion that his help on a breaker changed, `model/asks/change_answer.py`,
   the criteria that wait for his yes); with none, who approved the criteria and how many changed
   after that approval, and by whom (`You approved 5 criteria; 1 changed after, by the agent`);
2. the strip: the criteria, their changes after the approval, the decisions taken for the owner
   by the rule of the pull request (`app/landing/pr_decisions.py`, `taken_for`), and the breakers;
3. the exceptions in view (`flags.py`): the breaker that waits, each change he did not take over,
   and each important decision with its reason in a few words and a link to its row (`dec-N`);
4. the fold: the personas' read, the approval and each change, as rows.

A task whose journal became one summary has an overview of what its record kept (`kept_of`): the
approval, each change after it and the flag of each one the owner did not take over, and no read,
decision or breaker, which went with its events.

The decisions stay rows of their own card under it, each closed until a click, so that a link to
`dec-N` still opens its row (decision 8 of the plan, by the personas)."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing.pr_decisions import taken_for
from lem.board.inputs.clock import stamp
from lem.board.inputs.names import plural
from lem.board.inputs.task.glance import Fold, Glance, Step
from lem.board.views.criteria import says
from lem.board.views.criteria.breakers import standing
from lem.board.views.criteria.flags import change_flags, flags_of, waiting, whom
from lem.board.views.criteria.terms import BY_WHOM, criteria_count
from lem.model.asks import change_answer
from lem.model.decisions.changes import changes_of
from lem.records.decisions import Breaker, CriterionChanged

if TYPE_CHECKING:
    from lem.board.inputs.parts import Row
    from lem.board.inputs.task.criteria import Approve
    from lem.board.inputs.text import Icon, Look
    from lem.board.views.world import Seen, World
    from lem.records.approvals import Approval

ID = "crit-glance"
# Who approved the criteria, as the verdict says it, by the approval's `by`: the words before and
# after the count of the criteria.
APPROVED = MappingProxyType(
    {
        "owner": ("You approved", ""),
        "lem": ("Lem approved", " in your name, on the fast track"),
        "read": ("The personas’ read froze", ", with no wait for you"),
        "alone": ("Approved without you:", ", as the task ran alone"),
    }
)
# Who approved them, as the step of the criteria says it.
BY = MappingProxyType(
    {
        "owner": "approved by you",
        "lem": "approved by Lem in your name",
        "read": "frozen by the personas’ read",
        "alone": "approved without you",
    }
)
# The looks and icons of the overview.
YOU: Look = "you"
DONE: Look = "done"
WARN: Icon = "triangle-exclamation"
CHECK: Icon = "check"
PAGE: Icon = "file-lines"
LIST: Icon = "list-check"
TOOK = "Your answer on the criteria is on record: the task’s session takes it"
FOLD = "What happened to the criteria"
# The steps that need no fact of the record.
WAITS = Step(label="Criteria", sub="wait for your yes", look=YOU, icon=PAGE)
UNAPPROVED = Step(label="Criteria", sub="not approved yet", icon=PAGE)
UNCHANGED = Step(label="Unchanged", sub="since the approval", look=DONE, icon=CHECK)
NO_DECISION = Step(label="No decision taken for you", icon=LIST)


def glance_of(
    world: World, seen: Seen, approve: Approve | None, reads: tuple[Row, ...]
) -> Glance:
    """The overview of the tab, with the card of the criteria's wait `approve` and the rows of
    the read, the approval and the changes, `reads`, which its fold holds."""
    look, icon, verdict = waits_of(seen, approve) or approved_of(seen)
    return Glance(
        id=ID,
        look=look,
        icon=icon,
        verdict=verdict,
        steps=steps_of(world, seen, approve),
        flags=flags_of(world, seen),
        fold=fold_of(reads),
    )


def kept_of(world: World, seen: Seen, reads: tuple[Row, ...]) -> Glance | None:
    """The overview of the tab of a task whose journal became one summary: who approved the
    criteria and how many changed after, the strip of the criteria and their changes, each
    change the owner did not take over, and the fold of the approval and the changes, `reads`,
    which its record kept; None with no approval on record. Its read, its decisions and its
    breakers went with the events, so this overview names none of them."""
    if not seen.record.task.criteria.approvals:
        return None
    look, icon, verdict = approved_of(seen)
    found = (criteria_step(world, seen, None), changes_step(seen))
    return Glance(
        id=ID,
        look=look,
        icon=icon,
        verdict=verdict,
        steps=tuple(step for step in found if step is not None),
        flags=change_flags(seen),
        fold=fold_of(reads),
    )


def fold_of(reads: tuple[Row, ...]) -> Fold | None:
    """The fold of the rows `reads`, or None with none."""
    if not reads:
        return None
    return Fold(id="crit-more", said=FOLD, count=len(reads), rows=reads)


def waits_of(seen: Seen, approve: Approve | None) -> tuple[Look, Icon, str] | None:
    """The verdict of a decision that waits for the owner: the breaker that holds the task,
    his Yes or No on a changed criterion, or the criteria's wait for his yes; None with
    none."""
    breaker = waiting(seen)
    if breaker is not None:
        return YOU, WARN, f"Breaker {breaker.id} waits for you: {breaker.what}"
    change = answer_waits(seen)
    if change is not None:
        said = f"Your Yes or No on criterion {change.criterion} waits: it changed {whom(change)}"
        return YOU, WARN, said
    if approve is None:
        return None
    if approve.took:
        return "quiet", CHECK, TOOK
    return YOU, PAGE, approve.head


def answer_waits(seen: Seen) -> CriterionChanged | None:
    """The first change of a criterion whose ask of the owner's Yes or No still waits
    (`change_answer.waits`), the one wait that green counts for it; None with none."""
    task = seen.record.task
    changes = (one for one in task.decisions if isinstance(one, CriterionChanged))
    return next((one for one in changes if change_answer.waits(task, one)), None)


def approved_of(seen: Seen) -> tuple[Look, Icon, str]:
    """The verdict with no wait: who approved the criteria, and what changed after."""
    approvals = seen.record.task.criteria.approvals
    if not approvals:
        return "quiet", PAGE, "The criteria are not approved yet"
    said = approved_words(approvals[-1])
    changes = changes_of(seen.record.task).changes
    if not changes:
        return DONE, CHECK, said
    count, whos = changed(changes)
    return YOU, WARN, f"{said}; {count} changed after, {whos}"


def approved_words(approval: Approval) -> str:
    """Who approved how many criteria: `You approved 5 criteria`."""
    before, after = APPROVED[approval.by]
    count = criteria_count(len(approval.criteria))
    return f"{before} {count}{after}"


def changed(changes: tuple[CriterionChanged, ...]) -> tuple[int, str]:
    """How many criteria changed after the approval, and by whom (`by the agent`, `by the
    agent and by decision 7`)."""
    count = len({one.criterion for one in changes})
    whos = list(dict.fromkeys(map(whom, changes)))
    last = whos.pop()
    if not whos:
        return count, last
    first = ", ".join(whos)
    return count, f"{first} and {last}"


def steps_of(world: World, seen: Seen, approve: Approve | None) -> tuple[Step, ...]:
    """The strip: the criteria, their changes, the decisions taken for the owner, the
    breakers."""
    found = (
        criteria_step(world, seen, approve),
        changes_step(seen),
        decisions_step(seen),
        breakers_step(seen),
    )
    return tuple(step for step in found if step is not None)


def criteria_step(world: World, seen: Seen, approve: Approve | None) -> Step:
    """The step of the criteria: how many, and who approved them, or that they wait."""
    approvals = seen.record.task.criteria.approvals
    if approve is not None and not approve.took:
        return WAITS
    if not approvals:
        return UNAPPROVED
    approval = approvals[-1]
    when = stamp(approval.at, world.clock.now, world.clock.zone)
    who = BY[approval.by]
    count = criteria_count(len(approval.criteria))
    return Step(
        label=count,
        sub=f"{who} · {when}",
        look=DONE,
        icon=CHECK,
    )


def changes_step(seen: Seen) -> Step | None:
    """The step of the changes after the approval; None before an approval."""
    if not seen.record.task.criteria.approvals:
        return None
    changes = changes_of(seen.record.task).changes
    if not changes:
        return UNCHANGED
    count, whos = changed(changes)
    return Step(label=f"{count} changed after", sub=whos, look=YOU, icon=WARN)


def decisions_step(seen: Seen) -> Step:
    """The step of the decisions taken for the owner, by the rule of the pull request
    (`taken_for`), how many are important, and who took them."""
    taken = taken_for(seen.record.task)
    if not taken:
        return NO_DECISION
    weighty = sum(1 for one in taken if says.importance(seen.record, one))
    names = (BY_WHOM.get(one.by, one.by) for one in taken)
    whos = ", ".join(dict.fromkeys(names))
    count = plural(len(taken), "decision")
    return Step(
        label=f"{count} taken for you",
        sub=f"{weighty} important · by {whos}" if weighty else f"by {whos}",
        look=YOU if weighty else DONE,
        icon=LIST,
    )


def breakers_step(seen: Seen) -> Step | None:
    """The step of the breakers: how many, and where the newest stands; None with none."""
    every = seen.record.task.decisions
    breakers = [one for one in every if isinstance(one, Breaker)]
    if not breakers:
        return None
    now, look = standing(seen, breakers[-1])
    count = plural(len(breakers), "breaker")
    return Step(
        label=count,
        sub=now,
        look=look,
        icon=WARN if look == YOU else CHECK,
    )
