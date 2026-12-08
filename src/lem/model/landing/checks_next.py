"""The line of a passed run of the checks: the step due after it, as the world read again
after the run gives it (`checks_said.ended`).

The world of the run's start does not know a base that moved during the run, and a line read
from it named the review where the branch goes onto the new base. So the run's end reads origin
again and says the step that is due on it: the review, the filing, the proposal, the move onto
origin's base with the reason `base` gives (a conflict, an approval that stands, another round
the merge agent asked), a new round, a wait. When origin did not read again, the line is the one
of the world of the run's start, and it says so.
"""

from types import MappingProxyType

from lem.model.landing import base
from lem.model.landing.world import Due
from lem.records.base import Frozen, Sha

# How many characters of a commit the line names.
SHORT = 9
NOTHING = "nothing for you"
# The words after "the checks passed; " for each step that can follow a passed run, in
# `phases.preparing` and `phases.opened`; `{why}` is the due step's why.
LINES = MappingProxyType(
    {
        "read": f"the review runs, {NOTHING}",
        "file": f"{{why}}, so they are filed next, {NOTHING}",
        "explainer": f"a builder makes the pull request's explainer page next, {NOTHING}",
        "propose": f"no review is due, so it is proposed, {NOTHING}",
        "checks": f"they run again, as {{why}}, {NOTHING}",
        "start": f"a new round starts, as {{why}}, {NOTHING}",
        "merged": (
            "the forge shows the pull request merged, so its bookkeeping comes next, "
            f"{NOTHING}"
        ),
        "merge-review": f"the merge agent reads it next, {NOTHING}",
        "wait": "the landing waits: {why}",
    }
)
# Any other step: its name and its why, with no word on who acts.
OTHER = "the next step is `{step}`: {why}"
# The why of a new round in the open phase ends with these words, which the line has already.
ROUND = ": a new round"
GOES = f"the task goes onto it and the checks run again, {NOTHING}"


class After(Frozen, frozen=True, kw_only=True):
    """What follows a passed run: the due step, origin's base it was read on, and whether
    origin did not read again after the run, so that both are those of the run's start."""

    due: Due
    base: Sha
    unread: bool = False


def line(slug: str, after: After | None) -> str:
    """The one line of a passed run: the step that `after` names, or, with no step known,
    the command that names it."""
    if after is None:
        return f"{slug}: the checks passed; `lem land next {slug}` names the next step"
    said = f"{slug}: the checks passed; {words(after)}"
    if not after.unread:
        return said
    return (
        f"{said}; origin did not read again after the run, so `lem land next {slug}` "
        "names the next step"
    )


def words(after: After) -> str:
    """The words of the step that `after` names."""
    due = after.due
    if due.step == base.STEP and due.why.startswith(base.OFF):
        return onto(due.why, after.base)
    why = due.why.removesuffix(ROUND)
    return LINES.get(due.step, OTHER).format(step=due.step, why=why)


def onto(why: str, newest: Sha) -> str:
    """The words of a branch that goes onto origin's base as it is now, with the reason
    `base.moved` gives after its `OFF`."""
    reason = why.removeprefix(base.OFF).removeprefix(": ")
    short = newest[:SHORT]
    if not reason:
        return f"the branch goes onto origin's base at {short}, {NOTHING}"
    if reason == base.CONFLICT:
        return f"origin's base moved to {short} with a conflict: {GOES}"
    return f"origin's base moved to {short}, and {reason}: {GOES}"
