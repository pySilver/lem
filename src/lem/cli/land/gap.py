"""`lem land gap`: the task's one gap round, and the builder that closes the gap.

    lem land gap SLUG

The step `land-merge` owns it.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import gap
from lem.cli import place

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land gap`."""

    slug: str


def run(call: Call) -> Envelope:
    """Write the gap round of the read that names a gap, and name its builder."""
    return gap.run(place.folder(), call.slug)


COMMAND = click.Command(
    "gap",
    params=[click.Argument(["slug"])],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "The gap the merge agent names, once for each task: its round on record, and the "
        "builder that closes it."
    ),
)
