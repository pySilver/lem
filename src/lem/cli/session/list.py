"""`lem session list`: the session that carries each task, or one task's.

    lem session list [SLUG]

The session that carries each task (`log.carrier`: its newest open, but not the owner's own
session once its here shape let it go), with the phase its task is in now, whether agterm still
has it, and its signs of work (`app/sessions/listing.py`). With `SLUG`, the row of that task
alone, read for that task only; refused when no task has that name, or when no session carries
it.
"""

import click
import msgspec

from lem.app.sessions import here, listing
from lem.cli import place
from lem.kernel import clock


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem session list`."""

    slug: str | None = None


def run(call: Call) -> tuple[listing.Listed, ...]:
    """The session that carries each task, or the one task's."""
    bound = here.bound(place.folder())
    if call.slug is None:
        return listing.list_sessions(bound, clock.now())
    return listing.task_session(bound, call.slug, clock.now())


COMMAND = click.Command(
    "list",
    params=[
        click.Argument(["slug"], required=False),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The session that carries each task, or with SLUG that task's alone.",
)
