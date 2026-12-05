"""`lem task plan-waits`: the committed plan waits for the owner's read.

    lem task plan-waits SLUG

The lead runs it when it stops after the plan (the task's record says `plan_only`, which the open
of a plan only or the owner's "go alone, plan only" sets), after `lem task planned`: the task
stays `planned`, held for the owner with the line `the owner reads the plan`
(`model/task/plan_read.py`). The board's server sends the plan to the task's thread in his Inbox,
with Build and Drop; his `lem task build` or his drop ends the wait. Its `say` is the one line the
session shows: the plan that waits, the board's address of the task's thread, and that he may
type his answer in the session. Refused for a task that is not planned with its plan on record,
and for one that another hold keeps.
"""

import click
import msgspec

from lem.app.tasks import plan_read
from lem.cli import place, thread
from lem.kernel.envelope import Envelope
from lem.model.owner import inbox_line
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task plan-waits`."""

    slug: str


def run(call: Call) -> Envelope:
    """Hold the task for the owner's read of its plan, and say its line with the thread's
    address."""
    space = places.workspace(place.folder())
    waits = plan_read.waits(space, call.slug)
    link = thread.link(space, call.slug)
    return Envelope(
        ok=True,
        outcome=msgspec.Raw(msgspec.json.encode(waits)),
        say=inbox_line.plan(call.slug, link),
    )


COMMAND = click.Command(
    "plan-waits",
    params=[click.Argument(["slug"])],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The committed plan waits for the owner's read, in the task's thread of his Inbox.",
)
