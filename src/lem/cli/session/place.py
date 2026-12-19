"""`lem session place`: whether `/lem new` asks the owner where the shape runs, and the line.

    lem session place SLUG [--fast]

The opener runs it before `lem task open`, so it needs no task on record: it gives `asks`, the
line about the session (with the track and review for `--fast`), whether the line names his
session's model and the seat's (`switch`), why his transcript did not read (`unread`), and
whether the line is on record as a line of an open that waits on the board (`recorded`), in place
of every line the caller's pane had (`app/sessions/shape_place.py`).
"""

import os

import click
import msgspec

from lem.app.sessions import here, shape_place
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem session place`."""

    slug: str
    fast: bool = False


def run(call: Call) -> shape_place.Placed:
    """Whether the owner is asked where the shape runs, and the line."""
    return shape_place.place(
        here.bound(place.folder()), call.slug, os.environ, fast=call.fast
    )


COMMAND = click.Command(
    "place",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--fast"],
            is_flag=True,
            help="The owner asked for the fast track. Ask about it on the same line.",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Whether the owner is asked where the shape of a new task runs, and the line.",
)
