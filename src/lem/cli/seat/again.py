"""`lem seat again`: the owner's go: the seat the settings name is tried again.

    lem seat again SLUG [--stand-in ROLE]

With no option it clears the blocks the seats' errors left. With a role it ends just
that role's active stand-in when the task's limits rule it out (`app/sessions/seats_again.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.sessions import here, seats_again
from lem.cli import place
from lem.cli.words import choice
from lem.kernel import clock
from lem.records.work import StandInRole

if TYPE_CHECKING:
    from lem.records.task import Task


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem seat again`."""

    slug: str
    stand_in: StandInRole | None = None


def run(call: Call) -> Task:
    """Try the seat the settings name again."""
    bound = here.local(place.folder())
    return seats_again.again(bound, call.slug, clock.now(), stand_in=call.stand_in).task


COMMAND = click.Command(
    "again",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--stand-in"],
            type=choice(StandInRole),
            help="end only this role's stand-in and retry the seat in the settings",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The owner's go: the seat the settings name is tried again.",
)
