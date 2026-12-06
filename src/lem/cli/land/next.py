"""`lem land next`: the due step of the landing, and why.

    lem land next SLUG

The step `land-merge` owns it. When the merge waits for the owner's word, it reads the tip of
the merge question his Inbox holds now from the board's server's record (`inbox_read.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import next as due
from lem.board.views import inbox_read
from lem.cli import place
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land next`."""

    slug: str


def run(call: Call) -> Envelope:
    """Say the due step of the landing, and why."""
    folder = place.folder()
    return due.due_now(
        folder, call.slug, inbox_tip(places.workspace(folder), call.slug)
    )


def inbox_tip(space: places.Workspace, slug: str) -> str | None:
    """The tip of the merge question of task `slug` that the owner's Inbox holds now: the
    server's sent message of the task's merge, with its thread; None while there is none."""
    record = inbox_read.read(space.state)
    sent = () if record is None else record.sent
    key = f"merge:{slug}"
    held = [one for one in sent if one.key == key and one.thread_id]
    asked = [one.tip for one in held if one.asks]
    return asked[-1] if asked else None


COMMAND = click.Command(
    "next",
    params=[
        click.Argument(["slug"]),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The due step of the landing, and why.",
)
