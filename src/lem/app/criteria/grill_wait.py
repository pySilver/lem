"""`lem criteria grill SLUG wait`: the wait of the owner's page for the grilling, which the
session starts in the background (`stages/interview.md`, step 5); a fresh session closes the
open agents instead (`prompts/session.md`). It only reads: it returns when no agent is open,
or when BOUND after the grilling's start has passed, its last sleep cut to that moment; then it
prints what `lem criteria grilled` prints, the agents still open and whether the bound passed.
It writes nothing: the session records each answer file that is there, then closes each agent
still open as failed (`lem criteria grill SLUG done --why`, with no stand-in).
"""

from typing import TYPE_CHECKING

from lem.app.criteria import grilled, where
from lem.kernel import clock
from lem.model.criteria import grilling
from lem.model.criteria.grill_lines import Told
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.task import Task

# Seconds between two looks of `wait` (a guess, as `lem session wait` takes).
EVERY = 10.0


class Waited(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What `wait` prints: what `lem criteria grilled` prints, the numbers of the agents still
    open, and whether the bound passed."""

    grilled: Told
    open: tuple[int, ...]
    passed: bool


def left(task: Task) -> float:
    """The seconds left before the bound of the task's grilling; 0 with no grilling."""
    found = task.criteria.grilling
    if found is None:
        return 0
    due = found.started + grilling.BOUND
    return max((due - clock.now()).total_seconds(), 0)


def waited(folder: Path, slug: str, pause: Callable[[float], None]) -> Waited:
    """`lem criteria grill SLUG wait`: look until no agent is open or the bound passed."""
    here = where.here_of(folder, slug)
    task = here.read().task
    while grilling.holds(task) and left(task) > 0:
        pause(min(EVERY, left(task)))
        task = here.read().task
    found = task.criteria.grilling
    grills = found.grills if found else ()
    return Waited(
        grilled=grilled.told_of(here),
        open=tuple(one.number for one in grills if grilling.is_open(one)),
        passed=found is not None and left(task) <= 0,
    )
