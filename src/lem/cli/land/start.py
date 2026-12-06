"""`lem land start`: start the landing of a ready task.

    lem land start SLUG [--conflicting]

Built by the step `land-base`: a round begins, goes on after a cut, or starts again for an open
task, counted in its relands. A project with no command of the checks blocks the task, and the
refusal says the block's one line, with the board's address of the task's thread in the owner's
Inbox.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import start
from lem.cli import place, thread
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land start`."""

    slug: str
    conflicting: bool = False


def run(call: Call) -> Envelope:
    """Start the landing of the task; a block for want of a command of the checks says its
    line with the board's address of the task's thread."""
    folder = place.folder()
    link = thread.link(places.workspace(folder), call.slug)
    return start.run(folder, call.slug, conflicting=call.conflicting, link=link)


COMMAND = click.Command(
    "start",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--conflicting"],
            is_flag=True,
            help="an open task the forge calls conflicting",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Start the landing of a ready task.",
)
