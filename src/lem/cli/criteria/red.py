"""`lem criteria red`: whether each criterion's tests pass on the branch and fail on the base.

The run is written to the task's record and printed. A run that does not hold is refused in the
words of its first test with a problem, as `criteria.main` on `main` exits 1 for it. A term, an
interrupt or a hangup while it runs ends its tests and removes its worktrees, then refuses with
each worktree that stays (`checks_red_places.stopped`). A
git of the run that fails holds the task for the owner's step, with its status kept, then
refuses (`checks_criteria.red`). The step `land-checks` owns it.

A run with tests takes a place of the test runs for them, both sides, after its wait in the
machine's line, which it tells on standard error as `lem fence` does (`checks_gate.Gate` with
`test`); past the time limit of a test run, 30 minutes from its place's take, it is refused
(`checks_red_run.placed`). Only this command gives the check a place of the test runs: the check
of a landing runs in the process that holds the landing's place, and the check of the polish
pass takes a landing's place only when the criteria name a test (`polish_run.placed`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import (
    checks_criteria,
    checks_gate,
    checks_group,
    checks_red_places,
    checks_tellers,
)
from lem.app.tasks import release
from lem.cli import place
from lem.kernel import clock
from lem.model.landing import checks_red
from lem.store import places

if TYPE_CHECKING:
    from lem.records.red import Red


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem criteria red`."""

    slug: str


def run(call: Call) -> Red:
    """Run the check of the task's criteria, write it on its record, and print it."""
    workspace = places.workspace(place.folder())
    record = release.checked(workspace.state, call.slug)
    gate = checks_gate.Gate(
        slug=call.slug,
        repo=workspace.checkout,
        teller=checks_tellers.Spoken(name="lem criteria red"),
        test=True,
    )
    with checks_red_places.stopped(call.slug), checks_group.trapped():
        made = checks_criteria.red(workspace, record, clock.now(), gate)
    refusal = checks_red.failed(made)
    if refusal:
        raise refusal
    return made


COMMAND = click.Command(
    "red",
    params=[
        click.Argument(["slug"]),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Whether each criterion's tests fail on the base.",
)
