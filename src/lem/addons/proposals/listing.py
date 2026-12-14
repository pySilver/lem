"""`lem proposals list`: every proposal of every record with no verdict yet, every one refuted,
passed or dropped on any day, and the newest run of each kind (`project.cmd_proposals_read` on
`main`).

A morning whose reviewer did not finish is read on the next one: a proposal with no verdict is
listed whatever its day. The newest run of the retro is the moment the next retro reads from; a
scan's run is in a record of its own kind, so it does not move it. A refuted or a passed
proposal carries the owner's notes on it that its item keeps (`note_items.py`), and a refuted one
whose item is gone those of `refuted_notes.py`, which the retro reads. A passed proposal carries
its review state, harm and why from `review/findings.json` (`review_findings.py`), so the judge
reads which passes are open, and which kept ones had their item go with the work that landed; a
pass an earlier release wrote has none there, and none here.
"""

from itertools import chain
from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import days, names, notes_listed, review_findings
from lem.addons.proposals.listed import DroppedOne, Listed, Newest, Read

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.proposals.record import DayRecord, Kind, Proposal, Run

GROUPS = ("undecided", "refuted", "passed", "dropped")

type Judged = tuple[str, Listed]
type Lists = dict[str, tuple[Listed, ...]]


def listed(state: Path) -> Read:
    """Every proposal of the state folder's records, by its verdict, and the newest runs."""
    records = days.every(state)
    refuted = notes_listed.refuted_items(state)
    findings = review_findings.read(state)
    judged_all = (judged_of(state, found, refuted, findings) for found in records)
    lists = grouped(tuple(chain.from_iterable(judged_all)))
    return Read(
        undecided=lists["undecided"],
        refuted=lists["refuted"],
        passed=lists["passed"],
        dropped=lists["dropped"],
        newest=newest_runs(records),
    )


def grouped(every: tuple[Judged, ...]) -> Lists:
    """The proposals of `every` by their group, each group in `GROUPS`."""
    found: dict[str, list[Listed]] = {group: [] for group in GROUPS}
    for named, one in every:
        found[named].append(one)
    return {group: tuple(kept) for group, kept in found.items()}


def judged_of(
    state: Path,
    found: days.Found,
    refuted: notes_listed.RefutedItems,
    findings: review_findings.Findings,
) -> tuple[tuple[str, Listed], ...]:
    """Each proposal of one record, with its group; `refuted` gives the item of each refuted
    proposal, and `findings` the review's finding of each pass."""
    kind, path, record = found
    return tuple(
        judged(state, record, base_of(kind, path, record, proposal), refuted, findings)
        for proposal in record.proposals
    )


def base_of(kind: Kind, path: Path, record: DayRecord, proposal: Proposal) -> Listed:
    """One proposal as the list gives it, with no verdict."""
    fields = msgspec.structs.asdict(proposal)
    fields["name"] = names.name_of(kind, record.date, proposal.number)
    return Listed(kind=kind, date=record.date, path=str(path), **fields)


def judged(
    state: Path,
    record: DayRecord,
    one: Listed,
    refuted_items: notes_listed.RefutedItems,
    findings: review_findings.Findings,
) -> tuple[str, Listed]:
    """The proposal's group and the proposal with its verdict and drop, when it has them: a
    drop first, then a refute, then a pass with its finding, when `findings` holds one."""
    number = one.number
    dropped = next((entry for entry in record.dropped if entry.number == number), None)
    if dropped is not None:
        return "dropped", DroppedOne(
            **msgspec.structs.asdict(one),
            said=dropped.said,
            day=dropped.day,
            item_path=dropped.item_path,
        )
    refuted = next((entry for entry in record.refuted if entry.number == number), None)
    if refuted is not None:
        return "refuted", notes_listed.refuted_one(one, refuted, refuted_items)
    passed = next((entry for entry in record.passed if entry.number == number), None)
    if passed is None:
        return "undecided", one
    return "passed", notes_listed.passed_one(state, one, passed, findings.of(one.name))


def newest_runs(records: tuple[days.Found, ...]) -> dict[Kind, Newest | None]:
    """The newest run of each kind, None for a kind with none."""
    newest: dict[Kind, Newest | None] = {"night": None, "retro": None, "scan": None}
    for kind, _, record in records:
        for run in record.runs:
            newest[kind] = newer(newest[kind], record, run)
    return newest


def newer(seen: Newest | None, record: DayRecord, run: Run) -> Newest | None:
    """The newer of `seen` and the run `run` of `record`."""
    if seen is not None and seen.at >= run.at:
        return seen
    return Newest(date=record.date, at=run.at, read=run.read)
