"""The task a start again opens, and the names and lines it gives.

The new task has the old one's ask, a record that names it (`resumed_from`), the status
`shaping`, a branch `TYPE/NEW`, the owner's words on the old task that carry (his careful word,
his stop after the plan, his "I review this one", his order, and what it waits behind), and his
word as its first decision, taken by him: the old task keeps its decisions as they were.
"""

from typing import TYPE_CHECKING

from lem.model.task.resumes import TYPES
from lem.records.decisions import Taken
from lem.records.task import Task

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.owner_word import OwnerWord

# The tag that keeps the old branch's tip on this Mac: no release tag (`vX.Y.Z`).
TAG = "lem/again/{0}"
# The line of the old task's drop.
LINE = "started again as {0}"
# The reason of the new task's first decision: its proof shows his word.
WHY = "the owner's word to start it again."


def tag_of(slug: str) -> str:
    """The tag of the start again of `slug`."""
    return TAG.format(slug)


def type_of(old: Task) -> str:
    """The type of the new task's branch: the old task's type, else its branch's, else
    `feat`."""
    if old.shape is not None:
        return old.shape.type
    prefix = (old.branch or "").split("/", 1)[0]
    return prefix if prefix in TYPES else "feat"


def decided(old: Task, word: OwnerWord, now: Moment) -> Taken:
    """The new task's first decision: the owner's start again, with his word."""
    return Taken(
        id=1,
        at=now,
        what=f"start {old.slug} again",
        chose=f"the owner started {old.slug} again",
        why=WHY,
        by="owner",
        proof=word,
    )


def why_of(decision: Taken) -> str:
    """The reason a decision's line shows: `WHY` for a start again whose reason a release before
    stored as the local line of its proof, with his whole message; else its own."""
    proof = decision.proof
    if proof is not None and decision.why == proof.local_line():
        return WHY
    return decision.why


def made(old: Task, new: tuple[str, str], word: OwnerWord, now: Moment) -> Task:
    """The task `new` (its slug and its branch) that starts `old` again, opened `now`."""
    slug, branch = new
    return Task(
        slug=slug,
        ask=old.ask,
        backlog_item=old.backlog_item,
        opened=now,
        status="shaping",
        since=now,
        branch=branch,
        resumed_from=old.slug,
        part_of=old.part_of,
        after=old.after,
        order=old.order,
        plan_only=old.plan_only,
        owner_careful=old.owner_careful,
        owner_review=old.owner_review,
        decisions=(decided(old, word, now),),
    )


def comment(old: str, new: tuple[str, str], tag: str | None) -> str:
    """The comment the old task's pull request closes with: why, and where the work goes on."""
    slug, branch = new
    kept = (
        f" The commits of this branch stay under the tag {tag} on the owner's Mac."
        if tag
        else ""
    )
    return (
        f"Lem closes this pull request: the owner started {old} again. The work goes on in "
        f"{slug}, on the branch {branch}, from the base with what the first attempt "
        f"learned.{kept}"
    )
