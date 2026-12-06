"""`lem land run SLUG`: the one background command of a task's session that takes the fixed
steps before the review, `start`, a clean `base` with its setup, and `checks`, one after the
other (the plan's step 5, 2026-12-02: "the three steps before the review: the session's one
command takes them"). Its end starts the session's next turn, so no wake goes through the
mailbox. With `--go-on`, the owner's word to go on after he stopped the checks, his stop holds
the task no more, and the command takes the base when it is due, then the checks.

Each step is its own command's act (`start.act`, `base.act`, `checks_step.act`) under its step
lock, its task lock and its gate, and the right to take it is checked under that lock, from the
record and the world of that moment (`model/landing/fixed.py`): a second `lem land run`, or a
session's own `lem land start`, `base` or `checks` at the same moment, is refused `step-held` or
finds the step done, and the command looks again (`fixed_look.py`). None runs twice. When the
same step stays refused for LOOKS looks, the command says so, with the last refusal, which names
who holds the step.

It stops at the first outcome that needs a judgment or the owner, and prints that outcome
(`fixed_said.py`): a step's own refusal survives a fault of the look after it, which goes beside
it as the due step's why; a fault of a step itself is a fault of the command (exit 3). The block
of `start` for want of a command of the checks gives its line as the command's, with the board's
address of the task's thread that the command line reads. A step that holds the lock it waits
for. So a fresh session (each hand-over opens one) starts the same
command: a valid pass on record gives the review at once, a run that holds the task gives its
recorded end, a live run is waited for, and else the steps run.
"""

from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import base, checks_step, fixed_look, fixed_said, start, step
from lem.kernel.errors import Refusal
from lem.model.landing import fixed, phases
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.landing import frame
    from lem.kernel.envelope import Envelope
    from lem.model.landing.world import Verb

# The act of each step the command takes, on the step's context; the act of `start` takes the
# board's address of the task's thread as `link` too, for the line of its block.
ACTS: MappingProxyType[Verb, Callable[..., object]] = MappingProxyType(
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


def run(
    folder: Path,
    slug: str,
    pause: fixed_look.Pause | None = None,
    *,
    go_on: bool = False,
    link: str | None = None,
) -> Envelope:
    """`lem land run SLUG`: take the due start, base and checks while they are the fixed kind,
    and say where it stopped, with the board's address `link` of the task's thread."""
    driver = fixed_look.Driver(
        workspace=places.workspace(folder),
        slug=slug,
        pause=pause or fixed_look.Pause(),
        go_on=go_on,
        link=link,
    )
    last: tuple[fixed_look.Look, fixed_said.StepRefused] | None = None
    for _ in range(LOOKS):
        look = driver.looked()
        if not look.takes:
            return fixed_said.said(driver, look)
        found = took(driver, look)
        if isinstance(found, tuple):
            last = found
        elif found is not None:
            return found
    return fixed_said.contended(driver, last)


def took(
    driver: fixed_look.Driver, look: fixed_look.Look
) -> Envelope | tuple[fixed_look.Look, fixed_said.StepRefused] | None:
    """Take the due step of `look` under its lock: None to look again after it, the look and
    the refusal to look again after a race, else where the command stops."""
    verb = verb_of(look.due.step)
    check = partial(fixed_now, go_on=driver.go_on)
    try:
        with step.held(driver.workspace.checkout, driver.slug, verb, check) as context:
            acted(driver, context, verb)
    except Refusal as refusal:
        stopped = refused_of(verb, refusal)
        if refusal.code in AGAIN:
            return look, stopped
        return fixed_said.after(driver, stopped)
    driver.ran.append(verb)
    return None


def acted(driver: fixed_look.Driver, context: frame.Context, verb: Verb) -> None:
    """The step's act under its lock, and the line of the end of the checks that it wrote,
    read there too, so that no other caller's line is this command's; or the line of the block
    its refusal says."""
    act = ACTS[verb]
    if verb == "start":
        act = partial(act, link=driver.link)
    try:
        act(context)
    except Refusal as refusal:
        heard(driver, context)
        driver.say = refusal.say or driver.say
        raise
    heard(driver, context)


def heard(driver: fixed_look.Driver, context: frame.Context) -> None:
    """Keep the line of the end of the checks that the step wrote, when it wrote one."""
    now = tasks.read(driver.workspace.state, driver.slug)
    driver.say = fixed_said.new_line(context.record, now) or driver.say


def fixed_now(context: frame.Context, *, go_on: bool) -> None:
    """Refuse the step under its lock when the record and the world of that moment say that
    it needs a judgment or the owner."""
    due = phases.due(context.record, context.world)
    why = fixed.judged(context.record, context.world, due.step, go_on=go_on)
    if why is not None:
        raise Refusal("judged", why, fixed.TAKES)


def verb_of(name: str) -> Verb:
    """The step `name` as the verb of the command that takes it."""
    return next(one for one in ACTS if one == name)


def refused_of(verb: Verb, refusal: Refusal) -> fixed_said.StepRefused:
    """The refusal of the step `verb` that ended the command, as that step gave it."""
    return fixed_said.StepRefused(
        step=verb, code=refusal.code, why=refusal.why, fix=refusal.fix
    )
