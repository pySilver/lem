"""Explain why a wait reaches the owner as a board link."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.addons.inbox import cards, merges
from lem.app.sessions.guard_rule import ANSWER_SECONDS
from lem.model.owner import verbs
from lem.model.owner.stalled import QUIET_SECONDS

if TYPE_CHECKING:
    from lem.addons.inbox.source import RowFacts

# The guard's minutes with no event of the task: before its status message, and after it.
QUIET = QUIET_SECONDS // 60
ANSWERED = ANSWER_SECONDS // 60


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


def merge_note(found: RowFacts) -> str:
    """A refused merge says why; a merge of a pull request that GitHub shows conflicting says
    that its session resolves the conflict (`board/duties/conflict.py` wakes it); any other
    unreviewed merge provides a board link only."""
    refused = merges.refusal_of(found)
    if refused:
        return f"The merge did not go through: {refused.line}"
    if found.row.conflict:
        return (
            "The pull request conflicts with its base. The task's session resolves the "
            "conflict, and the owner can check the pull request on the board."
        )
    return "The owner can check the pull request and its merge review on the board."


def card_note(found: RowFacts) -> str:
    """A card the Inbox cannot ask as one question is answered in the session."""
    return cards.SESSION


# The kinds of row whose note is their own.
OWN = MappingProxyType({"stopped": stopped, "merge": merge_note, "card": card_note})
