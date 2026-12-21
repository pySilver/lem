"""`lem serial`: run one command under the repository's one serial lock, in a place of the test
runs when the machine counts them (`app/landing/checks_serial.py`).

    lem serial -- COMMAND...

The command's own output is the output, and its exit status is the exit, with no envelope, as a
test runner's caller expects (`project.cmd_serial` on `main`); past its time limit of 30
minutes, when an agent started it, Lem stops the command and the exit is 124
(`app/landing/checks_group.py`). A refusal before the command starts prints its envelope with
exit 1. The step `land-checks` owns it.
"""

from typing import NoReturn

import click
import msgspec

from lem.app.landing import checks_serial
from lem.cli import place, worker_test


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem serial`."""

    command: tuple[str, ...]
    for_worker: str | None = None


def run(call: Call) -> NoReturn:
    """Run the command under the lock, and exit as it did."""
    folder = place.folder()
    with worker_test.environment(folder, call.for_worker, call.command) as environ:
        code = checks_serial.ran(folder, call.command, environ)
    raise click.exceptions.Exit(code)


COMMAND = click.Command(
    "serial",
    params=[
        worker_test.OPTION,
        click.Argument(["command"], nargs=-1, required=True),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Run one command under the repository's one serial lock, in a place of the test runs "
        "when the machine counts them."
    ),
)
