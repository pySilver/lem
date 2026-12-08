"""Which told files `lem proposals tell` sends, each written before its send, under the records'
lock (`reviewer_items.held`).

First each told file with no receipt (`told_sends.waiting_of`), which goes again as it is under
its key. Then each record of `night/` and `retros/`, of any day, whose proposals all have a
verdict and some of which no told file names yet: one new file `KIND-DAY-N.md` with those
proposals, `N` after the sends of that record already there. A record with a proposal that has
no verdict yet sends nothing and says which ones wait, so a night judged a day later is told by
the first retro after its verdicts. A record with no proposal sends nothing; the newest record
of each kind says so, and an older one is still. A record of `scans/` is not told here: the scan
that filed its proposals tells them in its own one message, so none reaches the owner twice.
"""

from typing import TYPE_CHECKING

from lem.addons.proposals import days, heads, item_files, names, told_sends, told_text
from lem.addons.proposals.told_files import FOLDER
from lem.kernel import files
from lem.records.base import Frozen
from lem.store import reviewer_items

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.record import DayRecord, Kind


class Held(Frozen, frozen=True, kw_only=True):
    """A record that sends nothing in this run: its name (`night of DAY`), and why."""

    record: str
    why: str


type Planned = tuple[tuple[told_sends.Send, ...], tuple[Held, ...]]

# The kinds whose records `lem proposals tell` sends; the scan sends its own.
TOLD: tuple[Kind, ...] = ("night", "retro")


def refuted_paths(state: Path) -> dict[str, str]:
    """The item of each refuted proposal, as a record names an item, by the proposal's name."""
    folder = state / reviewer_items.BACKLOG
    found = heads.refuted_items(item_files.backlog_heads(folder))
    recorded: dict[str, str] = {}
    for name, paths in found.items():
        recorded[name] = item_files.recorded(paths[0].name)
    return recorded


def held_of(record: DayRecord, told: set[int], *, newest: bool) -> Held | None:
    """Why the record sends nothing now, or None when it may tell its proposals."""
    named = f"{record.kind} of {record.date}"
    judged = told.union(one.number for one in record.refuted)
    judged.update(one.number for one in record.passed)
    untold = [one for one in record.proposals if one.number not in judged]
    waiting = [names.name_of(record.kind, record.date, one.number) for one in untold]
    if waiting:
        listed = ", ".join(waiting)
        return Held(record=named, why=f"no verdict yet on {listed}")
    if newest and not record.proposals:
        return Held(record=named, why="it holds no proposal")
    return None


def written(
    state: Path, record: DayRecord, sends: list[told_sends.Send], told: set[int]
) -> told_sends.Send | None:
    """Write the told file of the record's proposals that no told file names yet, after the
    sends of the record already there; None when every one is told."""
    numbers = tuple(one.number for one in record.proposals if one.number not in told)
    if not numbers:
        return None
    stem = told_sends.next_of(record, sends)
    path = state / FOLDER / f"{stem.text}.md"
    text = told_text.text_of(stem, record, numbers, refuted_paths(state))
    files.write_whole(path, text.encode())
    return stem, path


def told_of(
    state: Path, sends: told_sends.Sends, found: days.Found, latest: set[Path]
) -> told_sends.Send | Held | None:
    """The new told file of one record, or why it sends nothing, or None when all of it is
    told."""
    path, record = found[1:]
    mine = sends[record.kind, record.date]
    told = told_sends.told_numbers(mine)
    held = held_of(record, told, newest=path in latest)
    return held or written(state, record, mine, told)


def outcomes_of(
    state: Path, sends: told_sends.Sends
) -> list[told_sends.Send | Held | None]:
    """What each record of the state folder tells, oldest day first; a scan's record tells
    nothing here."""
    records = days.every(state, TOLD)
    latest = set({kind: path for kind, path, _ in records}.values())
    return [told_of(state, sends, found, latest) for found in records]


def planned(state: Path) -> Planned:
    """The told files to send, those that wait for their receipt first, and each record that
    sends nothing with why; the new files written."""
    with reviewer_items.held(state):
        sends = told_sends.sends_of(state)
        waiting = told_sends.waiting_of(sends)
        outcomes = outcomes_of(state, sends)
    made = tuple(one for one in outcomes if isinstance(one, tuple))
    held = tuple(one for one in outcomes if isinstance(one, Held))
    return (*waiting, *made), held
