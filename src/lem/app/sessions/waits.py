"""The loop of `lem session wait --until STATES | --event KIND`: one look at each turn, then a
pause, until one of the ends of `waiting` comes. A hold of the owner's step is `step`, never
`blocked`, and the quiet file counts from the last look that saw it, so no quiet end comes while
it stands."""

from typing import TYPE_CHECKING

import msgspec

from lem.app.sessions import wait_ends, waiting
from lem.model.landing import waits_for
from lem.records.base import Frozen
from lem.records.holds import Blocked, BreakerHold, OwnerHold, Parked
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime

    from lem.app.sessions.here import Here
    from lem.records.task import Task

type Clock = Callable[[], datetime]


class Asked(Frozen, frozen=True, kw_only=True):
    """The wait asked for: the task, the statuses or the kind that end it, the companion and
    the quiet file that end it too, the seconds between two looks, and the stable token of the
    companion's own pane, which the wait keeps from its first read of it (`followed`)."""

    slug: str
    until: tuple[str, ...] = ()
    event: str | None = None
    companion: str | None = None
    quiet: str | None = None
    every: float
    companion_pane: str | None = None


def wait_for(
    here: Here, asked: Asked, clock: Clock, pause: Callable[[float], None]
) -> waiting.Waited:
    """Look until the wait ends; each look reads the files and the terminal again."""
    before = waiting.counted(here, asked.slug, asked.event)
    began = clock()
    quiet = began
    ended = None
    while ended is None:
        asked = followed(here, asked)
        ended, quiet = looked(
            here,
            asked,
            before,
            wait_ends.Moments(began=began, quiet=quiet, now=clock()),
        )
        if ended is None:
            pause(asked.every)
    return ended


def followed(here: Here, asked: Asked) -> Asked:
    """The wait asked for, with the stable token of its companion's left pane once a read
    gives one: the pane of the companion's own program, opened with it, which the wait follows
    from then on, also when agterm moves the other pane into the left one at that program's
    end."""
    if asked.companion is None or asked.companion_pane is not None:
        return asked
    token = waiting.left_token(here, asked.companion)
    return msgspec.structs.replace(asked, companion_pane=token)


def looked(
    here: Here, asked: Asked, before: int, moments: wait_ends.Moments
) -> tuple[waiting.Waited | None, datetime]:
    """One look: how the wait ends now, or None while it goes on; and the moment the quiet
    counts from, which a look that sees a hold of the owner's step moves to itself. The
    companion's end counts from the wait's start all the same."""
    task = tasks.read(here.where.state, asked.slug).task
    base = waiting.Waited(task=task.slug, status=task.status, since=task.since)
    entry = (
        waiting.entry_of(here, asked.slug, asked.event, before) if asked.event else None
    )
    held = hold_word(task)
    if held == STEP:
        moments = msgspec.structs.replace(moments, quiet=moments.now)
    if entry is not None or {task.status, held} & set(asked.until):
        return msgspec.structs.replace(base, entry=entry, hold=held), moments.quiet
    return wait_ends.otherwise(here, asked, base, moments), moments.quiet


# The word of a hold of the owner's step, which `blocked` does not name.
STEP = "step"


def hold_word(task: Task) -> str | None:
    """The word `--until` names the task's hold by: `held` for the owner's or a breaker's,
    `step` for a hold of the owner's step, else `blocked`, `parked` or `release`, as `main`'s
    states named them."""
    hold = task.hold
    if hold is None:
        return None
    if waits_for.step_of(task) is not None:
        return STEP
    if isinstance(hold, (OwnerHold, BreakerHold)):
        return "held"
    words = (("blocked", Blocked), ("parked", Parked))
    return next((word for word, kind in words if isinstance(hold, kind)), "release")
