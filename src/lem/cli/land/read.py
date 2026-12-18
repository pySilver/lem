"""`lem land read`: the review's read: what is due, or its record.

    lem land read SLUG [--record FILE] [--limited]

The step `land-review` builds it (`app/landing/review.py`). `--limited` is the session's word
that the task limits the review: Lem keeps it in the task's record, and at this read and each
later one of the task, a bare one too, records no early review itself and gives the brief to a
reviewer, which checks the early answer against the limits.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import review
from lem.cli import place, thread
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land read`."""

    slug: str
    record: str | None = None
    limited: bool = False


def run(call: Call) -> Envelope:
    """Say what review is due, or record a review: the early read Lem takes itself, or the
    one the agent ran (`--record`), with the board's address of the task's thread for the
    line of a stop that its record makes."""
    folder = place.folder()
    link = thread.link(places.workspace(folder), call.slug)
    return review.run(folder, call.slug, call.record, link, limited=call.limited)


COMMAND = click.Command(
    "read",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--record"], help="a JSON file that says what the review was and found"
        ),
        click.Option(
            ["--limited"],
            is_flag=True,
            help=(
                "the task limits the review: from this read on, a reviewer checks the early "
                "read against the limits, and Lem records none itself"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The review's read: what is due, or its record.",
)
