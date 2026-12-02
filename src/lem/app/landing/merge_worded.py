"""The criteria that the owner's own words approved with no second yes, as the merge agent's
brief gives them (`owner_words`): his words, the criteria of that approval, and the criteria of
the approval before it. Whether the session wrote those criteria from his words and added
nothing is a judgment no code makes; the merge agent makes it (`prompts/merge.md`)."""

from typing import TYPE_CHECKING

from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.records.task import Task


class Worded(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """His words, each criterion of the approval that rests on them, and each criterion of
    the approval before it (none when it was the first)."""

    words: str
    criteria: tuple[str, ...]
    before: tuple[str, ...]


def worded(task: Task) -> Worded | None:
    """The newest approval of the task when it rests on his words; None otherwise."""
    approvals = task.criteria.approvals
    newest = approvals[-1] if approvals else None
    if newest is None or newest.words is None:
        return None
    earlier = next((one for one in approvals if one.number == newest.replaces), None)
    return Worded(
        words=newest.words,
        criteria=tuple(one.text for one in newest.criteria),
        before=tuple(one.text for one in earlier.criteria) if earlier else (),
    )
