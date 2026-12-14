"""The items a verdict will write, planned in full before anything is written: one item for each
area that passed, under the title the reviewer gives it. A refuted proposal gets no item: its
reason stays in its day's record and the owner's notes on it in `refuted_notes.py` (the owner's
pick A3 of 2026-12-13).

The proposals an item names identify its file after a cut-off between the item write and
the record write. A release before this one wrote a `worth: no` item for each refuted proposal,
and a state folder may still hold one: a retry that passes such a proposal removes its item.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.addons.proposals import heads, item_files, item_text, judging
from lem.addons.proposals.judgment import ItemMade

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.addons.proposals import verdicts


type Left = dict[str, list[Path]]


@dataclass(frozen=True, kw_only=True, slots=True)
class Plan:
    """Every verdict checked, the records read, the items to write with their texts, and the
    refuted items of an older release that a verdict that passes their proposal removes."""

    judged: tuple[judging.Judged, ...]
    records: verdicts.Records
    made: tuple[tuple[ItemMade, str], ...]
    left: Left


def planned(
    folder: Path, state: Path, given: verdicts.VerdictsGiven, today: dt.date
) -> Plan:
    """The plan of the verdicts `given`, read against the records of `state` and the items
    of `folder`; refused at the first verdict that does not hold."""
    every, records = judging.judged_all(state, given)
    taken = item_files.taken_names(folder)
    existing = item_files.backlog_heads(folder)
    return Plan(
        judged=every,
        records=records,
        made=passed_items(
            every, given.titles, today, taken, heads.passed_names(existing)
        ),
        left=heads.refuted_items(existing),
    )


def passed_items(
    every: tuple[judging.Judged, ...],
    titles: dict[str, str],
    today: dt.date,
    taken: set[str],
    existing: dict[frozenset[str], str],
) -> tuple[tuple[ItemMade, str], ...]:
    """The item of each area that passed, with its text."""
    areas = judging.areas_of(every)
    named = judging.titled(areas, titles)
    return tuple(
        passed_item(
            area,
            named[area],
            today,
            entries,
            existing.get(frozenset(name for name, _ in entries))
            or item_files.free_name(item_files.slug_of(named[area]), taken),
        )
        for area, entries in areas.items()
    )


def passed_item(
    area: str,
    title: str,
    today: dt.date,
    entries: list[item_text.Entry],
    filename: str,
) -> tuple[ItemMade, str]:
    """The item of one area that passed, at the chosen path, and its text."""
    path = item_files.recorded(filename)
    proposals = tuple(named for named, _ in entries)
    text = item_text.passed_text(title, area, today, entries)
    return ItemMade(area=area, title=title, path=path, proposals=proposals), text
