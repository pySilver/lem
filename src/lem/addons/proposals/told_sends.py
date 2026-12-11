"""The told files of the state folder, `told/KIND-DAY-N.md` (`told_files.py`), by the record each
told: which wait for their receipt, which proposals and which runs' lines of builder decisions they
name, and the number of the next send.

A told file whose receipt, the `.json` beside it, is not there waits: its send did not go, or
its reply was lost, and it goes again as it is under the same key.
"""

import datetime as dt
from collections import defaultdict
from pathlib import Path

from lem.addons.proposals import told_files
from lem.addons.proposals.record import DayRecord, Kind
from lem.kernel.errors import Refusal

type Send = tuple[told_files.Stem, Path]
type Sends = dict[tuple[Kind, dt.date], list[Send]]


def unnamed(path: Path) -> Refusal:
    """The refusal of a file in the told folder whose name is no send's."""
    return Refusal(
        "told-name",
        f"{path}: a told file is named KIND-DAY-N.md, as night-2026-12-06-1.md",
        "move the file out of the folder; only lem proposals tell writes there",
    )


def sends_of(state: Path) -> Sends:
    """Every told file of the state folder, by its record's kind and day, the folder made when
    it is not there; refused for a name that is no send's."""
    folder = state / told_files.FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    found: Sends = defaultdict(list)
    for path in sorted(folder.glob("*.md")):
        stem = told_files.stem_of(path)
        if stem is None:
            raise unnamed(path)
        found[stem.kind, stem.day].append((stem, path))
    return found


def receipt_of(send: Send) -> Path:
    """The receipt of the told file of `send`, the `.json` beside it."""
    return send[1].with_suffix(".json")


def waiting_of(sends: Sends) -> tuple[Send, ...]:
    """The told files with no receipt beside them."""
    every = (send for listed in sends.values() for send in listed)
    return tuple(send for send in every if not receipt_of(send).is_file())


def told_numbers(sends: list[Send]) -> set[int]:
    """The numbers of the proposals that the told files `sends` of one record name."""
    texts = (path.read_text(encoding="utf-8") for _, path in sends)
    return {number for text in texts for number in told_files.numbers_in(text)}


def told_runs(sends: list[Send]) -> set[dt.datetime]:
    """The moments of the runs whose line of builder decisions the told files `sends` of one
    record carry."""
    texts = (path.read_text(encoding="utf-8") for _, path in sends)
    return {at for text in texts for at, _ in told_files.counted_in(text)}


def next_of(record: DayRecord, sends: list[Send]) -> told_files.Stem:
    """The next send of `record`, after the sends `sends` of it already there."""
    sent = [stem.send for stem, _ in sends]
    return told_files.Stem(
        kind=record.kind, day=record.date, send=max(sent, default=0) + 1
    )
