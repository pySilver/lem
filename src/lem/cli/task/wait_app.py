"""`lem task wait-app`: the task waits for the owner's update of Lem's app.

    lem task wait-app SLUG

The task's session runs it when the older app's line ends a command it cannot go on without
(`cli/older_app.py`): a command that only the session's plugin, newer than the app, has. The task
takes the hold of a release for the app's release, which names the owner's update of the app
(`app/tasks/wait_app.py`); the newer app lifts it on its first read, and the board's server wakes
the session with `lem: SLUG lifted`. It puts the hold in place of the owner's hold on a plan's
read. Refused when the session named no plugin (`LEM_PLUGIN_ROOT`), when the app is not behind
it, and over any other hold, which stays. Its `say` is the one line the session shows.
"""

import os

import click
import msgspec

from lem.app.tasks import wait_app
from lem.cli import place
from lem.hooks import versions
from lem.kernel.envelope import Envelope
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task wait-app`."""

    slug: str


def run(call: Call) -> Envelope:
    """Hold the task for the owner's update of the app, and say its line."""
    space = places.workspace(place.folder())
    waits = wait_app.waits(space, call.slug, os.environ)
    say = (
        f"{call.slug} waits for the owner's `{versions.APP_UPDATE}`; the newer app lifts "
        "the hold, and the task goes on in this session"
    )
    outcome = msgspec.Raw(msgspec.json.encode(waits))
    return Envelope(ok=True, outcome=outcome, say=say)


COMMAND = click.Command(
    "wait-app",
    params=[click.Argument(["slug"])],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Hold a task until the owner updates Lem's app, when its session cannot go on "
    "without a command that only its newer plugin has.",
)
