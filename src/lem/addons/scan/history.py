"""The day's records of the scan, `scan/DAY.json` of Lem's home folder (`records/scan_runs.py`):
read whole and written whole, and the names of their findings. `past.py` says what a new run
takes from them.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.records.scan_runs import ScanDay

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

type Kept = tuple[ScanDay, ...]


def path_of(folder: Path, day: dt.date) -> Path:
    """The record of `day` in the scan's folder."""
    return folder / f"{day.isoformat()}.json"


def read(path: Path) -> ScanDay | None:
    """The record at `path`, None when there is none."""
    try:
        body = path.read_bytes()
    except FileNotFoundError:
        return None
    try:
        return msgspec.json.decode(body, type=ScanDay)
    except msgspec.DecodeError as error:
        raise Refusal(
            "scan-record",
            f"{path} is no record of the scan: {error}",
            f"the owner moves {path} out of its folder; the scans it held are read again",
        ) from error


def write(path: Path, record: ScanDay) -> None:
    """Write the record whole."""
    formatted = msgspec.json.format(msgspec.json.encode(record), indent=2)
    files.write_whole(path, b"".join((formatted, b"\n")))


def kept(folder: Path) -> Kept:
    """Every day's record of the scan's folder, oldest first."""
    found: list[ScanDay] = []
    for path in sorted(folder.glob("????-??-??.json")):
        record = read(path)
        if record is not None:
            found.append(record)
    return tuple(found)


def name_of(day: dt.date, number: int) -> str:
    """The name of finding `number` of the record of `day`: `scan DAY #N`."""
    return f"scan {day.isoformat()} #{number}"
