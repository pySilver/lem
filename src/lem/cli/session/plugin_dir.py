"""`lem session plugin-dir`: the folder --plugin-dir names on a launch line.

    lem session plugin-dir

The folder `--plugin-dir` names on a launch line of this Lem, the app's own data (through
Homebrew's `opt` link when that link holds it, `kernel.paths.lasting`, so that an upgrade leaves
it naming the new release), or null when the project loads the installed plugin; on a Mac that
runs Lem's own build of `main`, the link `current` of that build, whatever the project installs
(`adapters/main_plugin.py`).
"""

import os

import click
import msgspec

from lem.adapters import harness_claude
from lem.cli import place
from lem.kernel import paths
from lem.ports.place import Place
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem session plugin-dir`."""


class Folder(msgspec.Struct, frozen=True, kw_only=True):
    """The folder `--plugin-dir` names, null where the project loads the installed plugin and
    the Mac does not run `main`: the key the plan talk's pair reads
    (`harness/claude-code/plan-talk.md`)."""

    plugin_dir: str | None


def run(call: Call) -> Folder:
    """The folder --plugin-dir names, or None."""
    where = places.workspace(place.folder())
    home = paths.home(os.environ)
    at = Place(checkout=where.checkout, home=home, environ=os.environ)
    folder = harness_claude.bind(at).plugin_folder(paths.root())
    return Folder(plugin_dir=None if folder is None else str(folder))


COMMAND = click.Command(
    "plugin-dir",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The folder --plugin-dir names on a launch line.",
)
