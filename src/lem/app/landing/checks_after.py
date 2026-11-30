"""The world after a passed run of the checks, read again with a fetch, for the line of its end
(`checks_kept.end_of`, `model/landing/checks_next.py`).

The world of the run's start does not know a base that moved during the run, so the run's end
reads origin, the worktree and the forge again between the verdict and its one write. A
failure of that read loses no run: `checks_ready.began` removed the run before it, so the run
is written as ever, with the line of the world of its start, which says that origin did not
read again.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.landing import checks_kept
from lem.app.landing.world import gather
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.ports.faults import Unanswered
from lem.store import tasks

if TYPE_CHECKING:
    from lem.app.landing.checks_verdict import Verdict
    from lem.app.landing.frame import Context
    from lem.model.landing.world import World


def looked(context: Context, verdict: Verdict) -> World | None:
    """The world after a passed run, read again with a fetch; the world of the run's start
    after any other run, whose line names no next step; None when origin, the worktree or the
    forge did not read again."""
    if verdict.run.outcome != "passed":
        return context.world
    record = tasks.read(context.workspace.state, context.record.task.slug)
    try:
        return gather(context.ports, context.workspace, record, clock.now(), fetch=True)
    except Refusal, Unanswered:
        return None


def kept(context: Context, verdict: Verdict) -> tasks.Change:
    """The write of the run and its end, its line on the world read after the run."""
    after = looked(context, verdict)
    return partial(
        checks_kept.kept,
        world=after or context.world,
        verdict=verdict,
        at=clock.now(),
        unread=after is None,
    )
