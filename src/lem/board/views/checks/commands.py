"""The card of the commands on the tab Checks and review (`board_task.checks_tab` and `log_link`
on `main`): each command of the newest run of the checks (`model/landing/checks_result.py`), with
its result, its output on Artifacts and its last line in a closed fold.

No record holds when each command ran (`records/landing/checks.py`, `Outcome`;
`records/journal/landing.py`, `CommandEnd`): each row shows its run's start, the start of the
run's `checks` span, in the board's clock.
"""

from typing import TYPE_CHECKING

from lem.board.inputs.clock import stamp
from lem.board.inputs.names import plural
from lem.board.inputs.task.checks import Command
from lem.board.views.artifacts.addresses import file_link
from lem.board.views.glance import last_line

if TYPE_CHECKING:
    from lem.board.inputs.parts import Link
    from lem.board.views.world import Seen, World
    from lem.model.landing.checks_result import Ran, RunResult


def command(world: World, seen: Seen, run: RunResult, at: int) -> Command:
    """The command `at` of the run, numbered from 0."""
    ran = run.commands[at]
    passed = ran.passed
    time = None
    if run.start is not None:
        time = f"at {stamp(run.start, world.clock.now, world.clock.zone)}"
    return Command(
        id=f"gate-{at}",
        look="done" if passed else "bad",
        icon="check" if passed else "triangle-exclamation",
        word=word_of(ran),
        command=ran.command,
        output=output(world, seen, ran),
        last=last_line(ran.last),
        time=time,
    )


def word_of(ran: Ran) -> str:
    """`passed`, `exit 1`, or `failed` for a command whose exit the end of the release before
    did not keep."""
    if ran.passed:
        return "passed"
    return "failed" if ran.exit is None else f"exit {ran.exit}"


def output(world: World, seen: Seen, ran: Ran) -> Link | None:
    """The link to a command's whole output on Artifacts, where the task's folder has it."""
    if ran.output is None or ran.output not in seen.files:
        return None
    title = f"Open its output, {ran.output}"
    return file_link(world, seen.record.task.slug, ran.output, "output", title)


def said_of(run: RunResult | None) -> str | None:
    """The card's line: how many commands passed, or how many of them did not."""
    if run is None or not run.commands:
        return None
    count = len(run.commands)
    failed = len(run.failed)
    if failed:
        return f"{failed} of {count} did not pass"
    return f"{plural(count, 'command')} passed"


def listed(world: World, seen: Seen, run: RunResult | None) -> tuple[Command, ...]:
    """Each command of the newest run of the checks."""
    if run is None:
        return ()
    count = len(run.commands)
    return tuple(command(world, seen, run, at) for at in range(count))
