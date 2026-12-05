"""`lem owner back`: the owner is back, and ends his "busy".

    lem owner back

`busy.json` of Lem's home folder says back: each task that went alone only because he was busy
asks him again, and a task he sent alone by its own "go alone" stays alone until his "with me" on
it. The options taken while he was busy stay, and those merges stay his (`app/owner/busy.py`).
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
    """The words of `lem owner back`: none."""


def run(call: Call) -> Envelope:
    """The owner is back, on every task of this machine."""
    heard = Busy(word="back", at=clock.now(), machine=machine.name())
    done = busy.backed(paths.home(os.environ), machine.checkouts(), heard)
    say = "The owner is back: each task that went alone only because he was busy asks him again."
    return here.enveloped(done, say)


COMMAND = click.Command(
    "back",
    params=[],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="The owner is back: each task that went alone by his busy asks him again.",
)
