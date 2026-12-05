""" "busy" and "back" from a reply of the owner's in his Inbox, for every repository of the
machine's board, as `lem owner busy` and `lem owner back` run them, at the moment the Inbox took
the reply (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, criteria 7 and 8, task 3;
`heard.py`)."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app.owner import busy
from lem.model.owner import words
from lem.records.busy import Busy

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.asks.inbox_heard import Heard
    from lem.app.owner.busy_repos import Binder


@dataclass(frozen=True, kw_only=True, slots=True)
class Machine:
    """What "busy" and "back" reach: Lem's home folder, the machine's name, the main checkouts
    its board shows, and the reach of a word in each."""

    home: Path
    name: str
    checkouts: tuple[Path, ...]
    bind: Binder


def on_machine(machine: Machine, heard: Heard) -> str:
    """Run "busy" or "back" said at the reply's moment: the line for the owner."""
    said = Busy(
        word="busy" if heard.word == words.BUSY else "back",
        at=heard.at,
        machine=machine.name,
    )
    if said.word == "busy":
        done = busy.busied(machine.home, machine.checkouts, said, machine.bind)
    else:
        done = busy.backed(machine.home, machine.checkouts, said)
    return busy.line_of(said, done)
