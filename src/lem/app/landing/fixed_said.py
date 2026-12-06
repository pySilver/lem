"""What `lem land run` prints where it stops (`fixed_run.py`): the steps it completed (`ran`), the
step due now with who takes it and why, the refusal of the step that ended it as that step gave
it (`refused`: the step, its code, why and fix), and the end of the checks that holds the task
(`held`: red, refused or stopped on this tip, with each command that failed and the file of its
output), so that a fresh session has the repair's inputs. The line of the run of the checks this
command took, never an older one, or of the block for want of a command of the checks that its
`start` wrote (`say`); the due step's own command (`next`) only when nothing refused and nothing
holds, since that command would run the checks again."""

from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from lem.app.landing import fixed_look, following, step_release
from lem.kernel.envelope import Envelope
from lem.kernel.errors import Fault, Refusal
from lem.model.landing.world import Due, Verb
from lem.records.base import Frozen
from lem.records.journal.landing import CheckEnd
from lem.store import tasks

if TYPE_CHECKING:
    from lem.records.record import Record


class StepRefused(Frozen, frozen=True, kw_only=True):
    """The refusal of the step that ended the command, as that step gave it."""

    step: Verb
    code: str
    why: str
    fix: str


class Ran(Frozen, frozen=True, kw_only=True):
    """What `lem land run` did and where it stopped."""

    ran: tuple[str, ...]
    due: Due
    refused: StepRefused | None = None
    held: CheckEnd | None = None


def ended(record: Record, outcome: Ran, say: str | None) -> Envelope:
    """What the command prints of `outcome`, for the task of `record`, with the line `say` of
    the run of the checks it took, or of the block its `start` wrote."""
    step_release.reportable(record, outcome.due)
    then = None
    if outcome.refused is None and outcome.held is None:
        then = following.following(record.task.slug, outcome.due)
    held = outcome.held
    if held is not None:
        failed = tuple(one for one in held.commands if not one.passed)
        outcome = replace(outcome, held=replace(held, commands=failed))
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(outcome)),
        say=say,
        following=then,
    )


def new_line(before: Record, after: Record) -> str | None:
    """The line of the end of the checks that `after` holds and `before` did not: the run this
    command took; None when it wrote none."""
    ends = [entry for entry in after.journal if isinstance(entry, CheckEnd)]
    known = sum(isinstance(entry, CheckEnd) for entry in before.journal)
    return ends[-1].say if len(ends) > known else None


def said(
    driver: fixed_look.Driver,
    look: fixed_look.Look,
    refused: StepRefused | None = None,
) -> Envelope:
    """What the command prints where it stops, from the look `look`."""
    ran = tuple(driver.ran)
    outcome = Ran(ran=ran, due=look.due, refused=refused, held=look.held)
    return ended(look.record, outcome, driver.say)


def after(driver: fixed_look.Driver, refused: StepRefused) -> Envelope:
    """Where a step that ended in a refusal leaves the task: a look again for the due step, or,
    when that look fails, the refusal with the look's failure as the due step's why."""
    try:
        look = driver.looked()
    except (Fault, Refusal) as failed:
        record = tasks.read(driver.workspace.state, driver.slug)
        why = f"the look after the refusal failed: {failed}"
        due = Due(step=refused.step, why=why)
        look = fixed_look.Look(record=record, due=due, takes=False, held=None)
    return said(driver, look, refused)


def contended(
    driver: fixed_look.Driver,
    last: tuple[fixed_look.Look, StepRefused] | None,
) -> Envelope:
    """Where the command stops after LOOKS looks: the last look and the last refusal, which
    names who holds the step, with no look again."""
    if last is None:
        return said(driver, driver.looked())
    look, refused = last
    return said(driver, look, refused)
