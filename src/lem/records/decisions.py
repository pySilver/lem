"""A task's decisions, each taken by a level of the ladder without the owner or by him, a
criterion's change, and a breaker (`decisions.py` on `main`). The three share one sequence of
numbers."""

from typing import Literal

from lem.records.base import Frozen, Moment, Tagged, TaskPath
from lem.records.owner_word import OwnerWord

# The level of the ladder that took a decision.
type Level = Literal["lead", "gate", "personas", "dialectic", "experts", "owner", "lem"]


class Story(Frozen, frozen=True, kw_only=True):
    """What an important decision carries (one by the dialectic or the experts, or left
    unsettled): a case of two numbered steps or more, how the case was had, and the cause."""

    case: tuple[str, ...]
    case_was: Literal["reproduced", "derived"]
    cause: str


class Answered(Frozen, frozen=True, kw_only=True):
    """One expert's answer to a decision of the experts, as the experts' record holds it: the
    model family of its seat (its agent, `claude` or `codex`) and the option it picked, None
    when no option fit."""

    family: str
    pick: str | None = None


class Taken(Tagged, tag="taken", frozen=True, kw_only=True):
    """A decision: what was asked, what was chosen and why, by which level, and what each
    level and persona said. A decision of the owner keeps his word, checked when it was
    logged (`proof`, a key beside the old ones: the two-release rule). A pick by time is one by
    `lem`: the recommended option of a card that waited `waited` minutes with no answer of the
    owner, which makes the pull request his, with its event's document `event-ID.md`; the pick
    by time is parked, and only a record of Lem 0.4.19 holds one (the two-release rule). A
    decision of the experts keeps each expert's answer with its model family (`answered`) and
    the folder of the experts' question that fed it (`brief`); one with no answers settles
    nothing by either value of `branch.one_lab`."""

    id: int
    at: Moment
    what: str
    chose: str
    why: str
    by: Level
    said: str | None = None
    undo: str | None = None
    options: tuple[str, ...] = ()
    votes: tuple[tuple[str, str], ...] = ()
    levels: tuple[tuple[str, str], ...] = ()
    unsettled: bool = False
    chart: str | None = None
    words: str | None = None
    breaker: int | None = None
    advisers: tuple[str, ...] = ()
    story: Story | None = None
    waited: int | None = None
    answered: tuple[Answered, ...] = ()
    brief: str | None = None
    proof: OwnerWord | None = None


class CriterionChanged(Tagged, tag="criterion", frozen=True, kw_only=True):
    """A criterion changed, added or removed after an approval, by a decision or by the lead
    or the personas."""

    id: int
    at: Moment
    how: Literal["changed", "added", "removed"]
    criterion: int
    why: str
    approval: int
    was: str | None = None
    now: str | None = None
    decision: int | None = None
    by: Literal["lead", "personas"] | None = None
    said: str | None = None


class Breaker(Tagged, tag="breaker", frozen=True, kw_only=True):
    """The circuit breaker: why it tripped, its document, and the hand-over. It waits for the
    owner's help, his start again or his drop; his help is a decision that names it, and his
    start again ends the task (`lem task again`). `explainer` is the name of
    the page of its stop that the command accepted, in the task's `explainer/` folder
    (`model/task/stop_pages.py`), a key beside the old ones: a breaker of the release before
    names none (the two-release rule)."""

    id: int
    at: Moment
    cause: Literal["irreversible", "criteria"]
    what: str
    document: TaskPath
    handoff: TaskPath
    irreversible: Literal["data", "system", "person", "money"] | None = None
    explainer: str | None = None


type Decision = Taken | CriterionChanged | Breaker
