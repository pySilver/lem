"""`lem land run SLUG`: the one background command of a task's session that takes the fixed steps
before the review, `start`, a clean `base` with its setup, and `checks`, one after the other.
Its end starts the session's next turn, so no wake goes through the mailbox. With `--go-on`,
the owner's word to go on after he stopped the checks, his stop holds the task no more, and the
command takes the base when it is due, then the checks. Each step runs under its own locks and
gate, so two callers never take it twice; a refusal is looked at again (`fixed_look.py`), and
the same one for LOOKS looks is said, naming who holds the step. It stops at the first outcome
that needs a judgment or the owner and prints it (`fixed_said.py`): a step's refusal keeps a
fault of the look after it beside it as the due step's why; a step's fault is the command's
(exit 3). A session's run takes no step the rule gives the board server; with `--front`, the
server's run at the front of the merge line takes those (`front_steps.py`, `front_end.py`). A
new session reads the record again, so it resumes without repeating a valid pass.
"""

from functools import partial
from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.landing import (
    base,
    checks_step,
    fixed_look,
    fixed_said,
    front_end,
    front_steps,
    start,
    step,
)
from lem.kernel.errors import Refusal
from lem.model.landing import fixed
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
        "explainer": front_steps.explained,
        "propose": front_steps.proposed,
    }
)
# The refusals after which the command looks again: another took the step, the step is not due
# any more, or it needs a judgment now.
AGAIN = frozenset(("step-held", "not-due", "judged"))
# How many looks may take a step: three steps, each looked at again after a race, or the five of
# the server's run. A bound, so that a step that stays due and keeps being refused ends the
# command.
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
    return looked(driver)


def front(
    folder: Path,
    slug: str,
    pause: fixed_look.Pause | None = None,
    *,
    link: str | None = None,
) -> Envelope:
    """`lem land run SLUG --front`: the board server's run at the front of the merge line,
    under its run lock: the steps of its run that the rule gives the server, each with its
    state line, and the stop line of an end before its proposal (`front_end.py`)."""
    driver = fixed_look.Driver(
        workspace=places.workspace(folder),
        slug=slug,
        pause=pause or fixed_look.Pause(),
        link=link,
        front=True,
    )
    with front_end.held(driver):
        return looked(driver)


def looked(driver: fixed_look.Driver) -> Envelope:
    """Take each step the command may take, look by look, and say where it stopped."""
    last: tuple[fixed_look.Look, fixed_said.StepRefused] | None = None
    for _ in range(LOOKS):
        look = driver.looked()
        if not look.takes:
            return ended(driver, look)
        found = took(driver, look)
        if isinstance(found, tuple):
            last = found
        elif found is not None:
            return found
    look, refused = fixed_said.contended(driver, last)
    return ended(driver, look, refused, contended=True)


def ended(
    driver: fixed_look.Driver,
    look: fixed_look.Look,
    refused: fixed_said.StepRefused | None = None,
    *,
    contended: bool = False,
) -> Envelope:
    """What the command prints where it stops; the server's run writes its stop line first."""
    if driver.front:
        front_end.stopped(driver, look, refused, contended=contended)
    return fixed_said.said(driver, look, refused)


def took(
    driver: fixed_look.Driver, look: fixed_look.Look
) -> Envelope | tuple[fixed_look.Look, fixed_said.StepRefused] | None:
    """Take the due step of `look` under its lock: None to look again after it, the look and
    the refusal to look again after a race, else where the command stops."""
    verb = verb_of(look.due.step)
    check = partial(fixed_now, driver=driver, page=look.seen.page)
    try:
        with step.held(driver.workspace.checkout, driver.slug, verb, check) as context:
            acted(driver, context, verb)
    except Refusal as refusal:
        stopped = refused_of(verb, refusal)
        if refusal.code in AGAIN:
            return look, stopped
        return ended(driver, fixed_said.after(driver, stopped), stopped)
    driver.ran.append(verb)
    return None


def acted(driver: fixed_look.Driver, context: frame.Context, verb: Verb) -> None:
    """The step's act under its lock, and the line of the end of the checks that it wrote,
    read there too, so that no other caller's line is this command's; or the line of the block
    its refusal says. The server's run keeps the tip whose page it copied, and writes the state
    line of the step (`front_end.took`)."""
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
    if verb == "explainer":
        driver.copied = context.world.tip
    if driver.front:
        front_end.took(driver, context, verb)


def heard(driver: fixed_look.Driver, context: frame.Context) -> None:
    """Keep the line of the end of the checks that the step wrote, when it wrote one."""
    now = tasks.read(driver.workspace.state, driver.slug)
    driver.say = fixed_said.new_line(context.record, now) or driver.say


def fixed_now(context: frame.Context, *, driver: fixed_look.Driver, page: bool) -> None:
    """Refuse the step under its lock when the record and the world of that moment say that
    the caller does not take it, or that it needs a judgment or the owner
    (`fixed_look.refused_now`)."""
    why = fixed_look.refused_now(context, driver, page=page)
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
