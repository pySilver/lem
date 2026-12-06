"""`lem land run`: take the fixed steps before the review, and say where they stop.

    lem land run SLUG [--go-on]

The session starts it in the background. It takes `start`, a clean `base` and `checks` while
they need no judgment, under their own locks and gate, and prints the outcome that ends it
(`app/landing/fixed_run.py`). `--go-on` is the owner's word to go on after he stopped the checks.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import fixed_run
from lem.cli import place, thread
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land run`."""

    slug: str
    go_on: bool = False


def run(call: Call) -> Envelope:
    """Take the task's fixed steps, and say where they stop; a block for want of a command of
    the checks says its line with the board's address of the task's thread."""
    folder = place.folder()
    link = thread.link(places.workspace(folder), call.slug)
    return fixed_run.run(folder, call.slug, go_on=call.go_on, link=link)


COMMAND = click.Command(
    "run",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--go-on"],
            is_flag=True,
            help="the owner's word to go on after he stopped the checks",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Take the start, a clean base and the checks, and say where they stop.",
)
