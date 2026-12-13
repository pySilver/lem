"""`lem waiting`: everything that waits for the owner, in its twelve groups, and its lines.

    lem waiting [--task SLUG]

Read only: each group of what waits for the owner, the lines of an open that wait with no task
(none with `--task`), the board's rows and stacks, and the count of the tasks that wait and the
lines (`app/owner/listing.py`). Its `say` is the lines a bare `/lem` says as they are: one for
each line of an open, with its request and the session that asks it, then one for each thing that
waits, with the task, what waits and where the owner acts, each thread of his Inbox by the board's
address at this machine (`app/owner/said.py`).
"""

from functools import partial

import click
import msgspec

from lem.app.owner import listing
from lem.cli import place, thread
from lem.kernel import clock
from lem.kernel.envelope import Envelope
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem waiting`."""

    task: str | None = None


def run(call: Call) -> Envelope:
    """Everything that waits for the owner, and its lines."""
    folder = place.folder()
    link = partial(thread.link, places.workspace(folder))
    told = listing.told(folder, call.task, clock.now(), link)
    encoded = msgspec.json.encode(told.waiting)
    return Envelope(ok=True, outcome=msgspec.Raw(encoded), say=told.say)


COMMAND = click.Command(
    "waiting",
    params=[
        click.Option(["--task"], help="only what waits for this task"),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="Everything that waits for the owner, in its twelve groups, and its lines.",
)
