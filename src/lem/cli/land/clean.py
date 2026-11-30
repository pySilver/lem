"""`lem land clean`: remove what a task that ended leaves, its worktree and its branch when a base
holds it whole, and name the backlog items a dropped or answered task's branch adds that never
landed.

    lem land clean SLUG

The step `land-merge` owns it.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import clean
from lem.cli import place

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land clean`."""

    slug: str


def run(call: Call) -> Envelope:
    """Remove what the ended task leaves, and name the items its branch never landed."""
    return clean.run(place.folder(), call.slug)


COMMAND = click.Command(
    "clean",
    params=[
        click.Argument(["slug"]),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Remove an ended task's worktree, and its branch when the base holds it; name the "
    "backlog items its branch adds that never landed.",
)
