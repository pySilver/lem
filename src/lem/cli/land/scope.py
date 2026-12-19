"""`lem land scope`: the end of a review round as out of scope, which its fix builder gave.

    lem land scope SLUG --round N --why REASON

See `app/landing/scope.py`.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import scope
from lem.cli import place

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land scope`."""

    slug: str
    round: int
    why: str


def run(call: Call) -> Envelope:
    """Record the end of the round as out of scope, with the fix builder's reason."""
    return scope.run(place.folder(), call.slug, call.round, call.why)


COMMAND = click.Command(
    "scope",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--round"],
            type=click.IntRange(min=1),
            required=True,
            help="the review round whose fix builder made no edit",
        ),
        click.Option(
            ["--why"],
            required=True,
            help=(
                "the fix builder's reason: the criterion, the risk or the step for which its "
                "fix needs the owner"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "End a review round as out of scope: the fix of one of its must-fix needs the "
        "owner, so the request goes on to him, not green, with that reason."
    ),
)
