"""`lem land early`: the draft of a fast task's page, while
its checks run.

    lem land early SLUG

The session runs it on the line `lem: SLUG early` that the checks' step tells it
(`app/landing/early.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import early
from lem.cli import place

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land early`."""

    slug: str


def run(call: Call) -> Envelope:
    """Publish the brief for the page."""
    return early.run(place.folder(), call.slug)


COMMAND = click.Command(
    "early",
    params=[click.Argument(["slug"])],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=("Draft the page of a fast task while its checks run."),
)
