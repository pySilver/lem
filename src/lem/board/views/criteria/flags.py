"""The exceptions in view on the overview of the tab Criteria and decisions (`glance.py`): the
breaker that waits for the owner, each change of an approved criterion he did not take over, and
each important decision (`says.py`, `importance`) with its reason in a few words, as `Decision 6:
makes the pull request not green`. A breaker and a decision carry a link that opens their row
(`breaker-N`, `dec-N`) through `tools/board-kit/controllers/panel.js`, which opens only the named
`<details>`: no row opens by itself (decision 8 of
`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`, by the personas)."""

from typing import TYPE_CHECKING

from lem.board.inputs.names import task_href
from lem.board.inputs.parts import Link
from lem.board.inputs.task.glance import Flag
from lem.board.views.criteria import says
from lem.board.views.criteria.approved import HOW
from lem.board.views.criteria.breakers import standing
from lem.board.views.criteria.terms import BY_WHOM, stop_words
from lem.model.decisions.changes import changes_of
from lem.records.decisions import Breaker, Taken
from lem.records.holds import BreakerHold

if TYPE_CHECKING:
    from lem.board.inputs.text import Look
    from lem.board.views.world import Seen, World
    from lem.records.decisions import CriterionChanged

YOU: Look = "you"


def whom(change: CriterionChanged) -> str:
    """Who changed a criterion, in a few words: `by the agent`, `by decision 7`."""
    if change.decision is not None:
        return f"by decision {change.decision}"
    who = BY_WHOM[change.by or "lead"]
    return f"by {who}"


def waiting(seen: Seen) -> Breaker | None:
    """The breaker that holds the task and waits for the owner, or None."""
    hold = seen.record.task.hold
    if not isinstance(hold, BreakerHold):
        return None
    every = seen.record.task.decisions
    numbered = {one.id: one for one in every if isinstance(one, Breaker)}
    breaker = numbered.get(hold.number)
    if breaker is None or standing(seen, breaker)[1] != YOU:
        return None
    return breaker


def flags_of(world: World, seen: Seen) -> tuple[Flag, ...]:
    """The exceptions in view: the breaker that waits, the changes, the important
    decisions."""
    waits = breaker_flags(world, seen)
    return waits + change_flags(seen) + important(world, seen)


def link_to(world: World, seen: Seen, row: str, named: str) -> Link:
    """A link that opens the row `row` of the tab, `dec-N` or `breaker-N`."""
    viewer = world.viewer
    slug = seen.record.task.slug
    href = task_href(viewer.base, slug, "criteria", viewer.view or "tasks")
    return Link(
        href=href,
        label="open",
        title=f"Open {named}",
        icon="arrow-right",
        frame=True,
        anchor=row,
    )


def breaker_flags(world: World, seen: Seen) -> tuple[Flag, ...]:
    """The breaker that waits for the owner, with why it stopped the build and a link to its
    row."""
    breaker = waiting(seen)
    if breaker is None:
        return ()
    link = link_to(world, seen, f"breaker-{breaker.id}", f"breaker {breaker.id}")
    why = stop_words(breaker.cause, breaker.irreversible)
    said = f"Breaker {breaker.id}: {why}"
    return (Flag(said=said, look=YOU, link=link),)


def change_flags(seen: Seen) -> tuple[Flag, ...]:
    """Each change of an approved criterion that the owner did not take over: the pull request
    is not green for it."""
    history = changes_of(seen.record.task).history
    return tuple(
        change_flag(past.change) for past in history if past.taken_over_by is None
    )


def change_flag(change: CriterionChanged) -> Flag:
    """A change he did not take over: `Criterion 7 changed during the build, by the agent`."""
    how, who = HOW[change.how], whom(change)
    said = f"Criterion {change.criterion} {how} during the build, {who}"
    return Flag(said=f"{said}: the pull request is not green for it", look=YOU)


def important(world: World, seen: Seen) -> tuple[Flag, ...]:
    """Each important decision, in the record's order."""
    taken = (one for one in seen.record.task.decisions if isinstance(one, Taken))
    found = (important_flag(world, seen, one) for one in taken)
    return tuple(flag for flag in found if flag is not None)


def important_flag(world: World, seen: Seen, taken: Taken) -> Flag | None:
    """An important decision with its reason in a few words and a link to its row, or None
    for one that is not important."""
    why = says.brief(seen.record, taken)
    if why is None:
        return None
    link = link_to(world, seen, f"dec-{taken.id}", f"decision {taken.id}")
    return Flag(said=f"Decision {taken.id}: {why}", look=YOU, link=link)
