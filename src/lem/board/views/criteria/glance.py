"""The overview that opens the tab Criteria and decisions. Its verdict is what waits for the
owner first: a breaker, his Yes or No on a changed criterion, Lem's question after his No, or the
criteria for his yes; with none, who approved and how many changed since, by whom. The decisions
count as the pull request counts them (`app/landing/pr_decisions.py`).

The waiting breaker, each change that green counts and each important decision with its reason
stay in view (`flags.py`). The read, the approval and the changes fold under them. The
decisions stay on their own card, so a `dec-N` link still opens its row.

A summarized journal shows only the approval, the later changes and their flags (`kept_of`): the
read, the decisions and the breakers went with the events.
"""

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
from lem.model.landing import green
from lem.records.decisions import Breaker, CriterionChanged

if TYPE_CHECKING:
    from lem.board.inputs.parts import Row
    from lem.board.inputs.task.criteria import Approve
    from lem.board.inputs.text import Icon, Look
    from lem.board.views.world import Seen, World
    from lem.records.approvals import Approval
    from lem.records.task import Task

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
# Lem's question after the owner's No on a change, by the number of the change back.
FOLLOWS = (
    "Lem’s question waits for you: what criterion {0} should say instead, after your No"
)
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
    change that green counts, and the fold of the approval and the changes, `reads`,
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
    his answer on a changed criterion (`answer_waits`), or the criteria's wait for his yes;
    None with none."""
    breaker = waiting(seen)
    if breaker is not None:
        return YOU, WARN, f"Breaker {breaker.id} waits for you: {breaker.what}"
    said = answer_waits(seen)
    if said is not None:
        return YOU, WARN, said
    if approve is None:
        return None
    if approve.took:
        return "quiet", CHECK, TOOK
    return YOU, PAGE, approve.head


def answer_waits(seen: Seen) -> str | None:
    """The owner's first answer that waits on a changed criterion, in the verdict's words: his
    Yes or No on a change (`change_answer.waits`), or, on a change his No put back
    (`change_answer.backs_of`), Lem's question of what it should say, by the number of the
    change back; None with none."""
    task = seen.record.task
    backs = change_answer.backs_of(task)
    change = first_wait(task, frozenset(back.id for back in backs.values()))
    if change is None:
        return None
    back = backs.get(change.id)
    if back is None:
        return f"Your Yes or No on criterion {change.criterion} waits: it changed {whom(change)}"
    return FOLLOWS.format(back.criterion)


def first_wait(task: Task, backs: frozenset[int]) -> CriterionChanged | None:
    """The first change of a criterion with an open ask of the owner's (`change_answer.waits`),
    each change back of `backs` left out; None with none."""
    changes = (one for one in task.decisions if isinstance(one, CriterionChanged))
    return next(
        (
            one
            for one in changes
            if one.id not in backs and change_answer.waits(task, one)
        ),
        None,
    )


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
    return (*change_mark(seen), f"{said}; {count} changed after, {whos}")


def change_mark(seen: Seen) -> tuple[Look, Icon]:
    """Warn only for a change that keeps the pull request from green. A question after the
    owner's No has its own warning in `waits_of`."""
    if green.counted(seen.record):
        return YOU, WARN
    return DONE, CHECK


def approved_words(approval: Approval) -> str:
    """Who approved how many criteria: `You approved 5 criteria`."""
    before, after = APPROVED[approval.by]
    count = criteria_count(len(approval.criteria))
    return f"{before} {count}{after}"


def changed(changes: tuple[CriterionChanged, ...]) -> tuple[int, str]:
    """How many criteria changed after the approval, and by whom."""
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
    look, icon = change_mark(seen)
    return Step(label=f"{count} changed after", sub=whos, look=look, icon=icon)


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
