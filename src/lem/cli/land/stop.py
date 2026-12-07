"""`lem land stop`: put back the hold of the stop after review rounds that keep leaving a
must-fix, which `lem land next` names while the rule stops the task and its hold is not on it.

    lem land stop SLUG

Task 2 of `docs/plans/2026-12-07-review-rounds-stop-after-three.md` builds it
(`app/landing/review_stop.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import review_stop
from lem.cli import place, thread
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land stop`."""

    slug: str


def run(call: Call) -> Envelope:
    """Put the stop's hold back, with the board's address of the task's thread in its line."""
    folder = place.folder()
    link = thread.link(places.workspace(folder), call.slug)
    return review_stop.run(folder, call.slug, link)


COMMAND = click.Command(
    "stop",
    params=[click.Argument(["slug"])],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Put back the hold of the stop after three review rounds in a row with a must-fix, "
        "which waits for the owner's answer."
    ),
)
