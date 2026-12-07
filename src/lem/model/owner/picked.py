"""A pick by time of the release before: a decision by `lem` with the minutes the card waited
(`Taken.waited`), its line, and the name of its event's document in the task's folder.

The pick by time is parked (the owner's ruling of 2026-12-03), and no release after Lem 0.4.19
makes one. A task of that release can still hold one, and until it lands the landing and the
board read it as that release did: the two-release rule. The merge's question in the Inbox
names it in the pick's reason of "Not green:" and attaches it (`addons/inbox/merges.events`).
A pick is a decision of the shared row of numbers, so its document `event-N.md` is named by it.
"""

from typing import TYPE_CHECKING

from lem.records.decisions import Taken

if TYPE_CHECKING:
    from lem.records.task import Task

STAMP = "%Y-%m-%d %H:%M UTC"


def said(decision: Taken) -> str:
    """The one line of the pick: what Lem took, when, and after how long."""
    stamp = decision.at.strftime(STAMP)
    waited = minutes(decision.waited or 0)
    return (
        f"Lem took the recommended option “{decision.chose}” at {stamp}: the card waited "
        f"{waited} with no answer of the owner."
    )


def picks(task: Task) -> tuple[Taken, ...]:
    """Each pick by time of the task."""
    return tuple(
        one
        for one in task.decisions
        if isinstance(one, Taken) and one.waited is not None
    )


def document(decision: Taken) -> str:
    """The name of the pick's event document in the task's folder."""
    return f"event-{decision.id}.md"


def minutes(count: int) -> str:
    """A count of minutes in words: "1 minute", "30 minutes"."""
    return f"{count} minute" if count == 1 else f"{count} minutes"
