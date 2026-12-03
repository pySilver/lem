"""A question of a task past the owner's yes to its criteria, and the one line that says what
waits for his answer.

Past his yes, a question that comes back to him is one page with the whole picture
(`harness/claude-code/ask-owner.md`), and the task goes on with all work that does not need the
answer: the agent that asks names the work that waits (`holds`), or says why the task cannot go
on at all (`stopped`). The row of "Waits for you", `lem waiting`, the card's page and the Inbox
say that in the same line, which stays true while the question is open. Before his yes (the
interview, the criteria that wait for it) the shape keeps its own form.
"""

from typing import TYPE_CHECKING

from lem.records.holds import OwnerHold

if TYPE_CHECKING:
    from lem.records.record import Record
    from lem.records.task import Task

# The waits of the shape: a task under one of them is not past his yes, whatever it approved
# before (a change of the criteria waits for his yes again). `skip-read` is a hold of Lem 0.4.8
# that `lem ask`, which reads a record with no release stop, still meets.
SHAPE = frozenset(("interview", "criteria", "skip-read"))
# The approvals that are his yes: his own, and Lem's in his name on the fast track.
HIS = frozenset(("owner", "lem"))
# The statuses of a task in its landing.
LANDING = frozenset(("landing", "open"))


def after_yes(task: Task) -> bool:
    """Whether the task is past the owner's yes: an approval of its criteria on record, out
    of the shape, and no wait of the shape on it."""
    hold = task.hold
    shaping = task.status == "shaping" or (
        isinstance(hold, OwnerHold) and hold.on in SHAPE
    )
    return bool(task.criteria.approvals) and not shaping


def his_yes(task: Task) -> bool:
    """Whether the task is past the owner's own yes: past his yes, its newest approval his own
    (`owner`) or Lem's in his name on the fast track for a request that is his own sentence
    (`lem`, `lem criteria approve --small`, `model/criteria/approvers.by_lem`), and no task of
    a night. An approval without him (`alone`) and the lead's after the personas' read (`read`)
    are no yes of his."""
    approvals = task.criteria.approvals
    newest = approvals[-1].by if approvals else None
    return after_yes(task) and newest in HIS and task.night is None


def proposed(record: Record) -> bool:
    """Whether the task is in its landing or has a proposal on record: a question of it waits
    for him, so that no merge passes a pick by time."""
    landing = record.landing
    return record.task.status in LANDING or bool(landing and landing.proposed)


def meanwhile(stopped: str | None, holds: tuple[str, ...]) -> str | None:
    """The line of what waits for the answer, a fact of the question for as long as it is
    open: the whole task, or only the work named; None for a question that says neither. It
    never says what the session does now, which the board shows apart."""
    if stopped:
        return f"The whole task waits for this answer: {plain(stopped)}."
    if holds:
        named = "; ".join(plain(one) for one in holds)
        return f"Only this waits for the answer: {named}. The rest of the task does not wait."
    return None


def plain(words: str) -> str:
    """The words as one part of a line: no space around them and no full stop at the end."""
    return words.strip().rstrip(".")
