"""`lem probe remove`: each probe of a task goes, or the one named.

    lem probe remove SLUG [--probe NAME]

A probe in which a process runs stays, named with each process's pid and program; one git does
not remove stays, named with git's words; each other is still tried, and the refusal gives a fix
for each that stays by its own name (`app/tasks/probes_gone.py`). It reads no task record. No
probe at all is no refusal: the result says none stood. A pane of agterm that Lem opened for the
task, once a newer session of the task carries it, is refused and removes nothing
(`app/sessions/guarded.py`).
"""

import os

import click
import msgspec

from lem.app.sessions import guarded
from lem.app.tasks import probes_gone
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem probe remove`."""

    slug: str
    probe: str | None = None


def run(call: Call) -> probes_gone.Removed:
    """Remove the task's probes, or the one named, and say which went."""
    pane = guarded.pane_of(os.environ)
    return probes_gone.remove(place.folder(), call.slug, call.probe, pane=pane)


COMMAND = click.Command(
    "remove",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--probe"], help="the one probe to remove, by its name SLUG.probe-N"
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Remove each probe of a task, or the one named.",
)
