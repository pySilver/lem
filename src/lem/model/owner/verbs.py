"""What a row of what waits says the owner does, in the board's words (`board_model.wait_say` on
`main`, its `verb`): the terminal and the phone say the same.

The rest of the board's words for a row (where he acts, its icon, how its time reads) are the
board's views'.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.model.landing import review_stop, waits_for
from lem.model.owner import merging
from lem.model.owner.merges import repair_key
from lem.records.holds import OwnerHold
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.owner.looks import Row
    from lem.records.holds import Blocked
    from lem.records.task import Task

OLDER_RELEASE = "It began on an older release of Lem"
# The verb of the review's stop (`model/landing/review_stop.py`): a wait for the owner's answer.
REVIEW_STOP = (
    "Answer the review's stop: repair once more, merge with the findings filed, or drop"
)
# The verb of the question of what to repair, after the owner's Repair with no note on the merge
# question.
REPAIR = "Say what your repair of the pull request should change"
# The verb of an answered task's choice that waits in the owner's Inbox.
CHOICE = "Pick an option in your Inbox"
# The verbs that follow from the kind alone.
PLAIN = MappingProxyType(
    {
        "criteria": "Approve the criteria",
        "plan": "Read the plan",
        "review": "Read the merge review",
        "blocked": "Its session stopped: tell it what to do",
        "choice": CHOICE,
    }
)
# The verb of an ended task whose cleanup lacks its session.
CLEANS = MappingProxyType(
    {
        "dropped": "No session cleans the dropped task",
        "landed": "No session cleans the merged task",
    }
)


def verb(row: Row, task: Task, landing: Landing | None) -> str:
    """The row's verb; of the question of what to repair, after the owner's Repair with no
    note on the merge question, a row of the kind `merge` with its own key
    (`merges.repair_key`), his words of it."""
    blocked = row.kind == "blocked"
    plain = blocked_verb(row, task) if blocked else PLAIN.get(row.kind)
    if row.say is not None:
        return OLDER_RELEASE
    if plain is not None:
        return plain
    if row.kind in {"session", "stopped"}:
        return session_verb(row, task)
    if row.kind == "merge":
        repairs = row.key == repair_key(row.task)
        return REPAIR if repairs else merge_verb(row, landing or Landing())
    return asked_verb(row, task)


def asked_verb(row: Row, task: Task) -> str:
    """The verb of a breaker, a task queued after dropped tasks, or his wait."""
    if row.kind == "breaker":
        return f"Read the breaker of {task.slug}"
    if row.kind == "after_dropped":
        names = " and ".join(row.after)
        verb = "was" if len(row.after) == 1 else "were"
        return f"{names} {verb} dropped: your word starts or ends this task"
    return capital(held_line(task))


def session_verb(row: Row, task: Task) -> str:
    """The verb of a task that lacks its session or whose session stopped, or whose due step
    its session did not start."""
    if row.kind != "stopped":
        lacks = CLEANS.get(task.status, "No session runs this task")
        return "Its session does not answer" if row.deaf else lacks
    if row.stalled:
        step = f"Its step {row.step}" if row.step else "A step of its landing"
        return f"{step} is due, and its session did not start it"
    if row.unread:
        return "Lem sees no work of it, and cannot read its session"
    return "Its session stopped: open a fresh one"


def merge_verb(row: Row, landing: Landing) -> str:
    """The verb of a merge that waits for the owner: a refusal, a conflict, why his approval
    on record does not stand now, or his merge."""
    if landing.intent is not None:
        return "Check the pull request on GitHub"
    refused = refused_verb(row, landing)
    if refused is not None:
        return refused
    if row.conflict:
        return "It conflicts with the base"
    if row.approval is not None:
        return f"The owner's approval does not stand: {row.approval}"
    pull = landing.pull
    number = f" #{pull.number}" if pull else ""
    return f"Merge the pull request{number}"


def refused_verb(row: Row, landing: Landing) -> str | None:
    """The verb of a refused merge of the proposed tip, by Lem or by GitHub, or None."""
    proposed, refused = landing.proposed, landing.refused
    if refused is None or proposed is None or refused.tip != proposed.tip:
        return None
    if merging.calls_after_base_refusal(
        landing,
        refused,
        base_tree=row.base_tree,
        read_after_refusal=row.read_after_refusal,
    ):
        return None
    if refused.source == "lem":
        return "The merge did not go through"
    return "GitHub refused the merge"


def blocked_verb(row: Row, task: Task) -> str:
    """The verb of a block: the owner's answer to the review's stop, his step of a hold that
    waits for a release of Lem or for his own step, the row's own line, or a session that
    stopped."""
    if review_stop.waiting(task) is not None:
        return REVIEW_STOP
    held = waits_for.held(task)
    if held is not None:
        return held_step(held)
    return PLAIN["blocked"] if row.why is None else capital(row.why)


def held_step(hold: Blocked) -> str:
    """The owner's step of a hold that waits for a release of Lem or for his own step
    (`model/landing/waits_for.py`), as the stop's own words: the hold's `why`, then its `fix`."""
    return f"{capital(hold.why)}; {hold.fix}"


def held_line(task: Task) -> str:
    """The line of the owner's wait, as the stage wrote it."""
    hold = task.hold
    if isinstance(hold, OwnerHold) and hold.line:
        return hold.line
    return "the task waits for you"


def capital(text: str) -> str:
    """The text with its first letter in capitals."""
    return text[:1].upper() + text[1:]
