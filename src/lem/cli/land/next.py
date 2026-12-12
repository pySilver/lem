"""`lem land next`: the due step of the landing, and why.

    lem land next SLUG [--record]

The step `land-merge` owns it. When the merge waits for the owner's word, it reads the tip of
the merge question his Inbox holds now from the board's server's record (`inbox_read.py`). With
`--record` it says where the landing stands from the task's record alone, with no fetch, no git
and no call to the forge (`app/landing/next_record.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import next as due
from lem.app.landing import next_record
from lem.board.views import inbox_read
from lem.cli import place
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land next`."""

    slug: str
    record: bool = False


def run(call: Call) -> Envelope:
    """Say the due step of the landing, and why; with `--record`, where it stands from its
    record alone."""
    folder = place.folder()
    if call.record:
        return next_record.status_now(folder, call.slug)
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
        click.Option(
            ["--record"],
            is_flag=True,
            help=(
                "Say where the landing stands from the task's record alone, with no fetch, no "
                "git and no call to GitHub, in words for the owner."
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The due step of the landing, and why.",
)
