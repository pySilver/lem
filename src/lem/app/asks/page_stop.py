"""Whether a page of an ask still runs, and Lem's stop of it
(`docs/plans/2026-12-04-questions-on-plannotator.md`, "The page at the Mac").

A page runs while its program runs and has printed no decision. Lem stops a page that agterm did
not show, with its end written as Lem's stop before any answer, and every page whose wait ended
while its program still runs: his answer on disk read after he closed the overlay, or his close
with no answer.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import taking
from lem.kernel import clock
from lem.model.asks import page_end
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from lem.app.asks.page_where import Started, Where
    from lem.ports.plannotator import Page as Running
    from lem.ports.plannotator import Plannotator


def runs(plannotator: Plannotator, running: Running) -> bool:
    """Whether the page's program still runs and has printed no decision."""
    try:
        return plannotator.annotated(running, 0) is None
    except Unanswered:
        return False


def stop_running(started: Started, plannotator: Plannotator) -> None:
    """Stop the page's program while it still runs, whatever ended the wait."""
    if runs(plannotator, started.running):
        plannotator.stop(started.running)


def stopped(where: Where, started: Started, plannotator: Plannotator) -> None:
    """Write the page's end as Lem's stop, then stop its program."""
    step = partial(page_end.ending, started.page.number, "stopped", clock.now())
    taking.wrote(where.state, where.slug, started.ask, step)
    plannotator.stop(started.running)
