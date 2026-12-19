"""`lem issue check`: whether origin's issues can be Lem's tracker; writes nothing.

lem issue check
"""

import os

import click
import msgspec

from lem.app import binding
from lem.app.tasks.issues import check
from lem.cli import place
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem issue check`."""


def run(call: Call) -> object:
    """Run the tracker's check; refused with each missing thing and its fix. It needs no .lem
    folder, since `/lem init` runs it while it examines a repository that Lem does not know yet."""
    checkout = places.checkout_of(place.folder())
    return check.check(binding.bound_for(checkout, os.environ))


COMMAND = click.Command(
    "check",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Whether origin's issues can be Lem's tracker; writes nothing.",
)
