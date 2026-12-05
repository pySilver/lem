"""The owner's word on every task of the machine, `busy.json` in Lem's home folder
(`records/busy.py`): read by every workspace of the machine, written only by a newer word.

A word whose moment is not newer than the file's changes nothing, so the same word said twice, a
reply read twice, or a word that a joined machine sends back writes nothing; the newest word
holds whatever the order in which they came.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files, folders, locks
from lem.kernel.errors import Fault
from lem.records.busy import Busy

if TYPE_CHECKING:
    from pathlib import Path

BUSY = "busy.json"
LOCK = "busy.lock"


def read(home: Path) -> Busy | None:
    """The owner's newest word on the machine; None with no file, which is no word."""
    path = home / BUSY
    try:
        return msgspec.json.decode(path.read_bytes(), type=Busy)
    except FileNotFoundError:
        return None
    except msgspec.DecodeError as error:
        raise Fault(f"{path} is no word of the owner's: {error}") from error


def said(home: Path, heard: Busy) -> tuple[Busy, bool]:
    """Keep the word `heard` when it is newer than the file's: the word in force after it, and
    whether the file was written."""
    folders.home_marked(home)
    with locks.held(home / LOCK):
        before = read(home)
        if before is not None and heard.at <= before.at:
            return before, False
        encoded = msgspec.json.encode(heard)
        files.write_whole(home / BUSY, b"".join((encoded, b"\n")))
    return heard, True
