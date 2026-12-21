"""`lem cast run-dir`: make a panel's own folder for a task.

lem cast run-dir SLUG

It prints the folder, `dir`: `panels/DAY` in the task's own folder, which the task's agents may
edit, or `panels/DAY-SLUG` in Lem's state folder for a slug of no task. It also prints the
family a read on the session's own family runs on: the `family`, the agent of the task's newest
session line (`claude` when it has none), and that line's `seat`, the model and effort a Codex
lead's launch named (null for Claude Code).
"""

import click
import msgspec

from lem.addons.cast import setup
from lem.cli.place import folder


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem cast run-dir`."""

    slug: str


def run(call: Call) -> dict[str, str | None]:
    """Make the panel's folder for the active worktree, and give the session's family."""
    here = folder()
    made = setup.run_dir(here, call.slug)
    agent, seat = setup.family(here, call.slug)
    return {"dir": made, "family": agent, "seat": seat}


COMMAND = click.Command(
    "run-dir",
    params=[
        click.Argument(["slug"]),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Make a panel's own folder for a task.",
)
