"""`lem task seen`: the owner's Seen of a careful change that the merge agent merged.

    lem task seen SLUG

It ends the task's row "Read what merged" of what waits for the owner, as the board's "Seen"
does (`app/tasks/seen.py`).
"""

import click
import msgspec

from lem.app.tasks import seen
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task seen`."""

    slug: str


def run(call: Call) -> seen.Seen:
    """Write the owner's Seen of what merged in the task."""
    return seen.seen(place.folder(), call.slug)


COMMAND = click.Command(
    "seen",
    params=[
        click.Argument(["slug"]),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The owner saw what the merge agent merged in a careful task: its row goes.",
)
