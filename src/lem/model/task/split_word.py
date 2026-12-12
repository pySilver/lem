"""The decisions of a task on its split, by their `what` "the split": the newest one the log holds,
which the pull request's first lines name (`app/landing/pr_feature.py`), and the owner's own
newest word on it, which keeps a task he chose as one pull request from a split
(`docs/plans/2026-12-12-split-refuses-after-one-pull-request.md`, task 1).

His newest word is the newest by its moment, the time he typed it or replied in the Inbox
(`OwnerWord.at`), since a session may log his earlier word after a later one
(`app/decisions/owner_word.py`, `ANY_TIME`): the log's order is not his order. A decision with no
proof, a record of the release before, goes by its own `at`, and two of the same moment by their
id. A lead's or Lem's decision on the split never counts as his: the lead logs its own split
before it runs `lem task split` (`stages/feature.md`, "The lead's split").
"""

from typing import TYPE_CHECKING

from lem.records.decisions import Taken

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.task import Task

# The `--what` of a decision on the split (`stages/plan.md`, `stages/feature.md`), and the
# `--chose` that keeps the task one pull request, each compared with case and the spaces at
# either end left out, so that "The split" and "One pull request" count too.
THE_SPLIT = "the split"
ONE_PULL_REQUEST = "one pull request"
OWNER = "owner"


def plain(text: str) -> str:
    """`text` as the matching reads it: case and the spaces at either end left out."""
    return text.strip().casefold()


def on_split(task: Task) -> tuple[Taken, ...]:
    """The task's decisions on the split, in the log's order."""
    return tuple(
        one
        for one in task.decisions
        if isinstance(one, Taken) and plain(one.what) == THE_SPLIT
    )


def split_decision(task: Task) -> Taken | None:
    """The newest decision of the task on the split, by its place in the log."""
    found = on_split(task)
    return found[-1] if found else None


def moment(one: Taken) -> tuple[Moment, int]:
    """When the owner gave the word of decision `one`, and its id for a tie: the moment of his
    proof, or the decision's own for one with no proof."""
    said = one.at if one.proof is None else one.proof.at
    return said, one.id


def owner_word(task: Task) -> Taken | None:
    """The owner's newest decision on the split, by the moment of his word."""
    his = tuple(one for one in on_split(task) if one.by == OWNER)
    return max(his, key=moment) if his else None


def kept_whole(task: Task) -> Taken | None:
    """The owner's decision that keeps the task one pull request, when his newest word on the
    split chose so; else None."""
    found = owner_word(task)
    if found is None or plain(found.chose) != ONE_PULL_REQUEST:
        return None
    return found
