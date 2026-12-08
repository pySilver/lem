"""`lem proposals list`: every proposal with no verdict, and the newest runs.

    lem proposals list

First it takes the owner's notes on the told files back from his Inbox into their items
(`addons/proposals/notes_listed.py`), so the retro reads every note he sent before it; then it
reads every record of the night, the retro and the scan (`addons/proposals/listing.py`).
"""

import os
from typing import TYPE_CHECKING

import click
import msgspec

from lem.addons.proposals import listing, notes_listed
from lem.app.asks import inbox
from lem.cli import place
from lem.kernel import clock
from lem.store import places

if TYPE_CHECKING:
    from lem.addons.proposals.listed import Read


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem proposals list`."""


def run(call: Call) -> Read:
    """The owner's notes taken first, then every proposal with no verdict, every verdict and
    drop with his notes, and the newest runs."""
    folder = place.folder()
    state = places.workspace(folder).state
    today = clock.now().astimezone().date()
    imported = notes_listed.first(state, lambda: inbox.bound(folder, os.environ), today)
    return msgspec.structs.replace(listing.listed(state), notes_read=imported)


COMMAND = click.Command(
    "list",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Take the owner's notes on the told files from his Inbox, then list every proposal "
        "with no verdict, and the newest runs."
    ),
)
