"""`lem task seen`: the owner's Seen of a careful change that the merge agent merged.

    lem task seen SLUG

Nothing waits for it: the command stays for a session of Lem 0.4.6 (`app/tasks/seen.py`).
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
    help="The owner saw what the merge agent merged in a careful task.",
)
