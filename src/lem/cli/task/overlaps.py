"""`lem task overlaps`: each other open task whose branch changes one of PATHs.

    lem task overlaps SLUG PATH...

A PATH ending in `/` meets every path under it. Each task listed carries its slug, status and
branch, and the files in common with the lines its branch changes in each; a task whose branch or
base does not read here carries no file and the reason (`app/tasks/overlaps.py`). A read: it
fetches nothing and writes nothing.
"""

import click
import msgspec

from lem.app.tasks import overlaps
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task overlaps`."""

    slug: str
    paths: tuple[str, ...]


def run(call: Call) -> tuple[overlaps.Met, ...]:
    """Each other open task whose branch changes one of the paths, or does not read."""
    return overlaps.overlaps(place.folder(), call.slug, call.paths)


COMMAND = click.Command(
    "overlaps",
    params=[
        click.Argument(["slug"]),
        click.Argument(["paths"], nargs=-1, required=True),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Each other open task whose branch changes one of PATHS, with the files in common.",
)
