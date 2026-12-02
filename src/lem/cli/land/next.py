"""`lem land next`: the due step of the landing, and why.

    lem land next SLUG [--wait]

With `--wait`, it waits while the board server takes the task's start, base or checks, and only
reads (`app/landing/next_wait.py`); it starts the server as each command does when none runs.
The step `land-merge` owns it.
"""

import contextlib
import os
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import next as due
from lem.app.landing import next_wait
from lem.board import ensure, look
from lem.cli import place
from lem.kernel import paths
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land next`."""

    slug: str
    wait: bool = False


def run(call: Call) -> Envelope:
    """Say the due step of the landing, and why; with `--wait`, once it is not the server's."""
    if not call.wait:
        return due.due_now(place.folder(), call.slug)
    return next_wait.waited(place.folder(), call.slug, server())


def server() -> next_wait.Server:
    """The board server of this machine as the wait reads it."""
    return next_wait.Server(
        may_start=os.environ.get("LEM_SERVE") != ensure.NO_START,
        lives=lives,
        start=lambda: look.looked("land", os.environ),
    )


def lives() -> bool:
    """Whether the board server of Lem's home folder lives; a home that does not read has
    none."""
    with contextlib.suppress(Refusal, OSError):
        return look.lives(paths.home(os.environ))
    return False


COMMAND = click.Command(
    "next",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--wait"],
            is_flag=True,
            help="wait while the board server takes the task's start, base or checks",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The due step of the landing, and why.",
)
