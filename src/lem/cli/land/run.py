"""`lem land run`: take the fixed steps before the review, and say where they stop.

    lem land run SLUG [--go-on] [--front]

The session starts it in the background. It takes `start`, a clean `base` and `checks` while
they need no judgment, under their own locks and gate, and prints the outcome that ends it
(`app/landing/fixed_run.py`). `--go-on` is the owner's word to go on after he stopped the checks.
`--front` is the board server's run at the front of the merge line, which the server's front duty
starts as a process of its own (`board/duties/front.py`).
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
    front: bool = False


def run(call: Call) -> Envelope:
    """Take the task's fixed steps, and say where they stop; a block for want of a command of
    the checks says its line with the board's address of the task's thread."""
    folder = place.folder()
    link = thread.link(places.workspace(folder), call.slug)
    if call.front:
        return fixed_run.front(folder, call.slug, link=link)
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
        click.Option(
            ["--front"],
            is_flag=True,
            help=(
                "the board's server's run at the front of the merge line, which its front "
                "duty starts"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Take the start, a clean base and the checks, and say where they stop.",
)
