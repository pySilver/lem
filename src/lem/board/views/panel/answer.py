"""Where the owner answers what waits for him in a task (`board_model.answer_of` on `main`): in
the task's own session; for a task queued after a dropped one, in any Lem session.

The words of each wait of his own hold are `held.py`'s.
"""

from typing import TYPE_CHECKING

from lem.board.views.panel import held
from lem.model.landing import waits_for
from lem.records.holds import Blocked, BreakerHold, OwnerHold

if TYPE_CHECKING:
    from lem.model.owner.looks import Rows
    from lem.records.task import Task

MERGE = "Merge the pull request on GitHub, or tell the task’s session to land it."
PLAN = "Read the plan, then tell the task’s session to build it or to drop the task."


def answer(task: Task, after: tuple[str, ...] = ()) -> str:
    """Where the owner answers the task; `after` names the dropped task it was queued
    behind."""
    hold = task.hold
    if after:
        return dropped(task.slug, after)
    if isinstance(hold, BreakerHold):
        return breaker(task.slug)
    return going(task)


def going(task: Task) -> str:
    """Where he answers a task no drop or breaker holds: a hold that waits for a release of
    Lem or for his step, the merge of an open task no block stops (`waits_for.stop_of`), his
    own wait, the plan, his block, or the task's session."""
    hold = task.hold
    waits = waits_for.held(task) or waits_for.stop_of(task)
    if task.status == "open" and waits is None:
        return MERGE
    if isinstance(hold, OwnerHold):
        return PLAN if hold.on == "plan" else held.answer(task, hold)
    if task.status == "planned":
        return PLAN
    if isinstance(hold, Blocked) and hold.after is None:
        return blocked_where(task, hold)
    return (
        f"Tell the task’s session to build it, or type /lem drop {task.slug} to end it."
    )


def blocked_where(task: Task, hold: Blocked) -> str:
    """Where he answers a block: his turn of a hold that waits for a release of Lem or for
    his step, or a session that stopped."""
    if waits_for.held(task) is not None:
        return turn(task)
    return blocked(task.slug, hold.why)


def turn(task: Task) -> str:
    """Where he answers a hold that waits for a release of Lem (`model/landing/waits_for.py`):
    nowhere, as the release lifts it and the board's server wakes the task's session; for the
    reviewer's prompt, in the pane the row's verb names; or for his step: in the task's
    session, after the step. The row's verb says the step."""
    drop = f"/lem drop {task.slug}"
    if waits_for.release_of(task) is not None:
        return (
            "Nothing to answer until the release lifts the hold. To end the task instead, "
            f"type {drop} in the task’s session."
        )
    if waits_for.prompt_of(task) is not None:
        return (
            "In the pane the step names: answer the prompt in that pane; the talk goes on "
            f"by itself. To end the task instead, type {drop} in the task’s session."
        )
    return (
        "In the task’s session, after the step: say go on there, or type "
        f"{drop} to end the task."
    )


def dropped(slug: str, after: tuple[str, ...]) -> str:
    """Where he answers a task queued after the dropped task `after`: in any Lem session."""
    names = " and ".join(after)
    verb = "was" if len(after) == 1 else "were"
    start, drop = f"start {slug} now", f"/lem drop {slug}"
    return (
        f"It waited for {names}, which {verb} dropped, so the result it "
        f"waited for never came. Type “{start}” to start it without that result, "
        f"or {drop} to end it, in any Lem session of this repository."
    )


def breaker(slug: str) -> str:
    """Where he answers a breaker: his help or his start again in the task's session, or his
    drop."""
    return (
        "Read its document, first on the task’s Overview. Then help in the task’s "
        "session, or type “start it again” there to start the task over from the base. "
        f"Or type /lem drop {slug} to end it."
    )


def blocked(slug: str, why: str) -> str:
    """Where he answers a task its session stopped with something it cannot settle alone:
    in that session, which waits for his word."""
    return (
        "The task’s session stopped on something it cannot settle alone: "
        f"“{why}”. Tell it what to do in the task’s session, or "
        f"type /lem drop {slug} there to end the task."
    )


def dropped_before(rows: Rows) -> tuple[str, ...]:
    """The dropped dependencies of the task on this panel."""
    return next((row.after for row in rows if row.after), ())
