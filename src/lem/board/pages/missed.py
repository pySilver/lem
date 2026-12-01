"""The pull requests a missed look starves now, as the kept board's version holds them
(`kept.py`): read from the workspace's records and `forge.json` at each tick of the watch, at the
wall clock, so the version moves when the set moves and an open page redraws its status bar,
also while the server's duties do not run. The set, not its age, goes into the version: the
version moves at the warning's time and at a look, not each second."""

from typing import TYPE_CHECKING

from lem.app.owner import forge, forge_open
from lem.kernel import clock

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.pages.snapshot import Snapshot


def starved(state: Path, found: Snapshot) -> tuple[int, ...]:
    """The numbers of the pull requests a missed look starves now, in the state folder `state`
    over the readable records of `found`."""
    looks = forge_open.looks_of(forge.read(state))
    hungry = forge_open.starved(found.read.readable, looks, clock.now())
    return tuple(sorted(hungry))
