"""`lem land run SLUG`: the one background command of a task's session that takes the fixed
steps before the review, `start`, a clean `base` with its setup, and `checks`, one after the
other (the plan's step 5, 2026-12-02: "the three steps before the review: the session's one
command takes them"). Its end starts the session's next turn, so no wake goes through the
mailbox.

Each step is its own command's act (`start.act`, `base.act`, `checks_step.act`) under its step
lock, its task lock and its gate, and the right to take it is checked under that lock, from the
record and the world of that moment (`model/landing/fixed.py`): a second `lem land run`, or a
session's own `lem land start`, `base` or `checks` at the same moment, is refused `step-held` or
finds the step done, and the command looks again (`fixed_look.py`). None runs twice.

It stops at the first outcome that needs a judgment or the owner, and prints that outcome
(`fixed_said.py`). A step that holds the lock it waits for, and before a run of the checks it
waits until the test processes that a run before it left are gone, or says that they still run.
So a fresh session after a dead one starts the same command: a valid pass on record gives the
review at once, a live run is waited for, and else the steps run.
"""

from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import (
    base,
    checks_left,
    checks_step,
    fixed_look,
    fixed_said,
    start,
    step,
)
from lem.app.tasks import where
from lem.kernel.errors import Refusal
from lem.model.landing import fixed, phases
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing import frame
    from lem.kernel.envelope import Envelope
    from lem.model.landing.world import Verb

# The act of each step the command takes.
ACTS: MappingProxyType[Verb, step.Act] = MappingProxyType(
    {
        "start": partial(start.act, conflicting=False),
        "base": base.act,
        "checks": checks_step.act,
    }
)
# The refusals after which the command looks again: another took the step, the step is not due
# any more, or it needs a judgment now.
AGAIN = frozenset(("step-held", "not-due", "judged"))
# How many looks may take a step: three steps, each looked at again after a race. A bound, so
# that a step that stays due and keeps being refused ends the command.
LOOKS = 8
# How long it waits for the processes a run of the checks before it left, in seconds. A guess
# (2026-12-02): a suite of the checks runs for minutes, and a run that died left one at most.
LEFT_SECONDS = 600.0


def run(folder: Path, slug: str, pause: fixed_look.Pause | None = None) -> Envelope:
    """`lem land run SLUG`: take the due start, base and checks while they are the fixed kind,
    and say where it stopped."""
    driver = fixed_look.Driver(
        workspace=places.workspace(folder), slug=slug, pause=pause or fixed_look.Pause()
    )
    for _ in range(LOOKS):
        said = taken(driver)
        if said is not None:
            return said
    return stopped(driver)


def taken(driver: fixed_look.Driver) -> Envelope | None:
    """One look, and the step it takes; what the command prints when it stops here, else
    None."""
    record, due, takes = driver.looked()
    found = left(driver) if takes and due.step == "checks" else ()
    if not takes or found:
        outcome = fixed_said.Ran(ran=tuple(driver.ran), due=due, left=found)
        return fixed_said.ended(record, outcome)
    return took(driver, due.step)


def took(driver: fixed_look.Driver, name: str) -> Envelope | None:
    """Take the step `name` under its lock; None to look again, else where the command
    stops."""
    verb = next(one for one in ACTS if one == name)
    try:
        step.landed(driver.workspace.checkout, driver.slug, verb, ACTS[verb], fixed_now)
    except Refusal as refusal:
        return refused(driver, verb, refusal)
    driver.ran.append(verb)
    return None


def refused(driver: fixed_look.Driver, verb: str, refusal: Refusal) -> Envelope | None:
    """After a refusal of the step `verb`: a look again when another took it or it is not due
    any more, else where the command stops, with the refusal as the step gave it."""
    if refusal.code in AGAIN:
        return None
    driver.ran.append(verb)
    return stopped(driver, fixed_said.refused_of(refusal))


def left(driver: fixed_look.Driver) -> tuple[int, ...]:
    """Wait until the processes that a run of the checks before this one left are gone, up to
    LEFT_SECONDS; those that still run then."""
    path = where.worktree(driver.workspace, driver.slug)
    pause = driver.pause
    since = pause.now()
    found = checks_left.left(path)
    while found and pause.now() - since < LEFT_SECONDS:
        pause.sleep(fixed_look.LOOK)
        found = checks_left.left(path)
    return found


def fixed_now(context: frame.Context) -> None:
    """Refuse the step under its lock when the record and the world of that moment say that
    it needs a judgment or the owner."""
    due = phases.due(context.record, context.world)
    why = fixed.judged(context.record, context.world, due.step)
    if why is not None:
        raise Refusal("judged", why, fixed_look.TAKES)


def stopped(
    driver: fixed_look.Driver, said: fixed_said.Refused | None = None
) -> Envelope:
    """What the command prints where it stops after a step: the due step now, from a look
    again, and the refusal of the step that ended it."""
    record, due, _ = driver.looked()
    outcome = fixed_said.Ran(ran=tuple(driver.ran), due=due, refused=said)
    return fixed_said.ended(record, outcome)
