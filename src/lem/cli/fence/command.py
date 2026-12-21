"""`lem fence`: run one test command in a place of the test runs, after its wait in the line of
the gate.

    lem fence -- COMMAND...

The command's own output is the output, and its exit status is the exit, with no envelope, as a
test runner's caller expects; past its time limit of 30 minutes, when an agent started it, Lem
stops the command and the exit is 124 (`app/landing/checks_group.py`); the wait's lines go to
standard error with `lem fence: ` before them. A refusal before the wait prints its envelope
with exit 1. The run's use case and the process table it reads load only when the command runs
(`app/landing/fence_run.py`).
"""

import importlib
from typing import NoReturn

import click
import msgspec

from lem.cli import place, worker_test


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem fence`."""

    command: tuple[str, ...]
    for_worker: str | None = None


def run(call: Call) -> NoReturn:
    """Wait in the line, run the command, and exit as it did."""
    fence = importlib.import_module("lem.app.landing.fence_run")
    folder = place.folder()
    with worker_test.environment(folder, call.for_worker, call.command) as environ:
        code = fence.ran(folder, call.command, environ)
    raise click.exceptions.Exit(code)


COMMAND = click.Command(
    "fence",
    params=[
        worker_test.OPTION,
        click.Argument(["command"], nargs=-1, required=True),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Run one test command in a place of the test runs, once one is free and no test run "
        "waits before it."
    ),
)
