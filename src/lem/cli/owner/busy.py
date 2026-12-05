"""`lem owner busy`: the owner is busy, and every task of this machine goes alone.

    lem owner busy

In each repository the machine's board shows, every task that did not end gets the owner's merge
mark, then `busy.json` of Lem's home folder says busy; then each task that goes alone by it has
each question that waits withdrawn in his Inbox, its recommended option taken, and its live
session woken, also when no question of it waits and when the command runs a second time. A
request somebody else wrote keeps its criteria for his yes (`app/owner/busy.py`).
"""

import os
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.owner import busy
from lem.app.sessions import here
from lem.cli.owner import machine
from lem.kernel import clock, paths
from lem.records.busy import Busy

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem owner busy`: none."""


def run(call: Call) -> Envelope:
    """The owner is busy, on every task of this machine."""
    heard = Busy(word="busy", at=clock.now(), machine=machine.name())
    home = paths.home(os.environ)
    done = busy.busied(home, machine.checkouts(), heard, machine.reach_of, typed=True)
    return here.enveloped(done, busy.line_of(heard, done))


COMMAND = click.Command(
    "busy",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The owner is busy: every task of this machine goes alone, and its merge is his.",
)
