"""`lem proposals verdict`: the reviewer's verdict on each proposal written, under the records'
lock (`project.cmd_proposals_verdict` on `main`).

Every verdict is checked before any is written (`planning.py`). A pass writes no item: its entry
in `review/findings.json` (`review_findings.py`), with the kept finding it came back after when its
verdict names one (`again`), and its day record's `passed` entry, with the path its kept item will
get. The refuted items and the review's findings are written before the
records, so that a cut-off leaves a proposal with no verdict, which the next list gives again, and
never a verdict with no item or no finding; a refuted proposal's record entry keeps its form, since
its item names it (the plan of 2026-12-13,
`docs/plans/2026-12-13-periodic-review-one-message.md`, decision 1).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import (
    days,
    drop_checks,
    item_files,
    planning,
    review_findings,
)
from lem.addons.proposals.judgment import Judgment
from lem.addons.proposals.record import DayRecord, Passed, Refuted
from lem.kernel import files
from lem.store import reviewer_items

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.addons.proposals import verdicts
    from lem.addons.proposals.judging import Judged


def judged(state: Path, given: verdicts.VerdictsGiven, today: dt.date) -> Judgment:
    """Write the verdicts `given` on `today`: the refuted items and the review's findings, then
    the records."""
    folder = state / reviewer_items.BACKLOG
    with reviewer_items.held(state):
        plan = planning.planned(folder, state, given, today)
        written(folder, plan)
        if plan.passes or plan.review.closed:
            review_findings.write(state, plan.review.findings)
        recorded(plan, today)
    refuted = (one.name for one in plan.judged if one.word == "refuted")
    return Judgment(
        day=today,
        refuted=tuple(refuted),
        passed=plan.passes,
        fixed=tuple(name for name, _ in plan.review.closed),
        decided_against=tuple(against for against, _ in plan.against),
    )


def removals(plan: planning.Plan) -> tuple[Path, ...]:
    """The refuted items that a verdict that passes their proposal removes."""
    passing = (one.name for one in plan.judged if one.word == "passed")
    return tuple(path for name in passing for path in plan.left.get(name, ()))


def changed_paths(plan: planning.Plan, leaving: tuple[Path, ...]) -> tuple[str, ...]:
    """The items the verdict can replace or remove, as paths from the checkout."""
    reused = (against.path for against, _ in plan.against)
    return (*reused, *(item_files.recorded(path.name) for path in leaving))


def written(folder: Path, plan: planning.Plan) -> None:
    """Write each refuted item of the plan whole, then remove the refuted items of the
    proposals that pass now; refuse a change to a claimed item before the first write."""
    leaving = removals(plan)
    drop_checks.not_held(folder.parent, changed_paths(plan, leaving))
    folder.mkdir(parents=True, exist_ok=True)
    for against, text in plan.against:
        _, _, name = against.path.rpartition("/")
        files.write_whole(folder / name, text.encode())
    for path in leaving:
        path.unlink(missing_ok=True)


def recorded(plan: planning.Plan, today: dt.date) -> None:
    """Add each verdict to its day's record, and write each record whole."""
    paths = {made.proposal: made.item_path for made in plan.passes}
    for one in plan.judged:
        enter(plan.records, one, paths, today)
    for found in plan.records.values():
        days.write(*found)


def enter(
    records: verdicts.Records, one: Judged, paths: dict[str, str], today: dt.date
) -> None:
    """Put the record of the verdict `one`, with the verdict added, in `records`."""
    key = (one.named.kind, one.named.day.isoformat())
    path, record = records[key]
    records[key] = (path, entered(record, one, paths, today))


def entered(
    record: DayRecord, one: Judged, paths: dict[str, str], today: dt.date
) -> DayRecord:
    """The record with the verdict `one` added; a pass with the path of its own item, which
    `paths` gives by the proposal's name."""
    number = one.named.number
    if one.word == "refuted":
        entry = Refuted(number=number, reason=one.said, day=today)
        return msgspec.structs.replace(record, refuted=(*record.refuted, entry))
    item_path = paths[one.name]
    passed = Passed(number=number, area=one.said, item_path=item_path, day=today)
    return msgspec.structs.replace(record, passed=(*record.passed, passed))
