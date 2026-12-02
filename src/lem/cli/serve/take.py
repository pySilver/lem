"""`lem serve take`: the board server's own run of a task's due start, base or checks.

    lem --repo CHECKOUT serve take SLUG

The board server starts it in a process of its own and does not wait for it
(`board/duties/landing.py`). It runs the step only when the rule gives it to the server, under
the same locks as `lem land start`, `base` or `checks`; else it prints the due step, as `lem
land next` does.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import server_step
from lem.cli import place

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem serve take`."""

    slug: str


def run(call: Call) -> Envelope:
    """Take the task's due start, base or checks when the server takes it."""
    return server_step.run(place.folder(), call.slug)


COMMAND = click.Command(
    "take",
    params=[click.Argument(["slug"])],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The board server's run of a task's due start, base or checks.",
)
