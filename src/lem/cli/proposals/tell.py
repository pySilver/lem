"""`lem proposals tell`: the judged proposals of the night and the retro to the owner's Inbox.

    lem proposals tell

It takes no day: each record of any day whose proposals all have a verdict, with the proposals
no told file names yet, goes as one message with `told/KIND-DAY-N.md` attached; a told file with
no receipt goes again as it is (`addons/proposals/telling.py`). The retro's line of builder
decisions goes with it, or alone when the newest retro has nothing else to tell. The retro's
session runs it after its reviewer.
"""

import os

import click
import msgspec

from lem.addons.proposals import telling
from lem.app.asks import inbox
from lem.cli import place
from lem.kernel import clock
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem proposals tell`."""


def run(call: Call) -> telling.Telling:
    """Tell the owner's Inbox each judged proposal not told yet."""
    folder = place.folder()
    space = places.workspace(folder)
    bound = inbox.bound(folder, os.environ)
    return telling.told(bound, space.checkout, space.state, clock.now())


COMMAND = click.Command(
    "tell",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "Send the owner's Inbox each judged proposal of the night and the retro not told yet, "
        "one message for each day's record with its file attached, and the retro's line of "
        "builder decisions, also from a retro with no proposal."
    ),
)
