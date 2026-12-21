"""Explain why a wait reaches the owner as a board link."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.addons.inbox import merges
from lem.app.sessions.guard_rule import ANSWER_SECONDS
from lem.model.landing import waits_for
from lem.model.owner import inbox_line, verbs
from lem.model.owner.stalled import QUIET_SECONDS

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts

# The guard's minutes with no event of the task: before its status message, and after it.
QUIET = QUIET_SECONDS // 60
ANSWERED = ANSWER_SECONDS // 60


# The note of the question of what to repair while no session of the task can take his answer.
REPAIR = (
    "The owner answered the merge question with Repair and no note. Its question of what to "
    "repair goes to him when a session of the task runs."
)


def note(found: RowFacts) -> str:
    """Say what prevents the task from taking an Inbox answer."""
    row = found.row
    if row.say:
        return row.say
    own = OWN.get(row.kind)
    if own is not None:
        return own(found)
    if row.deaf:
        return "The session does not answer a wake from Lem. The board shows what the owner can do."
    record = found.look.record
    return row.why or verbs.verb(row, record.task, record.landing)


def stopped(found: RowFacts) -> str:
    """Distinguish an unreadable stop from a confirmed stopped replacement, and both from a
    due step that its session did not start."""
    row = found.row
    if row.stalled:
        record = found.look.record
        said = verbs.verb(row, record.task, record.landing)
        return f"{said}. The owner can look at the session from the board."
    if row.unread:
        return (
            f"Lem saw no event of the task for {QUIET} minutes, nor in the {ANSWERED} "
            "minutes after it asked the session for its status, and it cannot read that "
            "session. The owner can look at the session at the Mac, and open a fresh one "
            "from the board when it is gone or does no work."
        )
    if row.restarted:
        return "The session stopped. Its replacement also stopped."
    return "The session stopped. The owner can open a fresh session on the board."


def blocked_note(found: RowFacts) -> str:
    """A block's line or verb; of a hold that waits for a release of Lem or for the owner's
    step (`model/landing/waits_for.py`), its `why` and its `fix` (`verbs.held_step`), and
    while no session of the task runs, that none runs and what opens one (`lacks`): the one
    message of the hold then names both (the owner's O13a)."""
    row = found.row
    record = found.look.record
    said = row.why or verbs.verb(row, record.task, record.landing)
    lacking = lacks(found)
    return said if lacking is None else f"{inbox_line.sentence(said)} {lacking}"


def lacks(found: RowFacts) -> str | None:
    """That no session of a task held for a release of Lem or for the owner's step runs, and
    what opens one, beside the pane of the reviewer's prompt; None for another task, or while
    its session runs."""
    task = found.look.record.task
    session = found.look.session
    if waits_for.held(task) is None or (session is not None and session.live):
        return None
    if waits_for.prompt_of(task) is not None:
        opens = (
            "the owner answers the prompt in that pane, and opens one from the board"
        )
    elif waits_for.release_of(task) is not None:
        opens = "when a newer Lem lifts the hold, the board's server opens one"
    else:
        opens = "the owner opens one from the board to say go on"
    return f"No session of {task.slug} runs now: {opens}."


def merge_note(found: RowFacts) -> str:
    """A refused merge says why; a merge of a pull request that GitHub shows conflicting says
    that its session resolves the conflict (`board/duties/conflict.py` wakes it); the question
    of what to repair says that it waits for a session; any other unreviewed merge provides a
    board link only."""
    if merges.repairs(found):
        return REPAIR
    refused = merges.refusal_of(found)
    if refused:
        return f"The merge did not go through: {refused.line}"
    if found.row.conflict:
        return (
            "The pull request conflicts with its base. The task's session resolves the "
            "conflict, and the owner can check the pull request on the board."
        )
    return "The owner can check the pull request and its merge review on the board."


# The kinds of row whose note is their own.
OWN = MappingProxyType(
    {"stopped": stopped, "merge": merge_note, "blocked": blocked_note}
)
