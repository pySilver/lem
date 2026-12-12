"""`lem session list`: each task's newest session, or one task's.

    lem session list [SLUG]

Each task's newest session that Lem opened, with the phase its task is in now, whether agterm
still has it, and its signs of work (`app/sessions/listing.py`). With `SLUG`, the row of that task
alone, read for that task only; refused when no task has that name, or when Lem opened no session
for it.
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
    """Each task's newest session, or the one task's."""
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
    help="Each task's newest session, or with SLUG that task's alone.",
)
