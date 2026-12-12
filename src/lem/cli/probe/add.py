"""`lem probe add`: a second copy of the repository for a task's session.

    lem probe add SLUG [--at COMMIT]

A detached worktree `SLUG.probe-N` beside the task's own under `.lem/worktrees/`, at COMMIT, else
at the HEAD of the task's worktree, else at origin's base of the task, with `checks.setup` run in
it (`app/tasks/probes.py`). It prints the probe's absolute path, its name, its commit and the
setup's commands with their exits. A task that ended is refused.
"""

import click
import msgspec

from lem.app.tasks import probes
from lem.cli import place


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem probe add`."""

    slug: str
    at: str | None = None


def run(call: Call) -> probes.Probe:
    """Make the probe and print where it is."""
    return probes.add(place.folder(), call.slug, call.at)


COMMAND = click.Command(
    "add",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--at"],
            help="the commit the probe stands at; else the task's worktree's HEAD, else "
            "origin's base",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Make a probe, a worktree beside the task's.",
)
