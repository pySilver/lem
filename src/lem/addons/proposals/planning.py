"""Plan every verdict before the first write. Open each pass and close what the judge found fixed.
Reserve a free item name per pass (`item_files.free_name`), but only the owner's Keep writes the
item in the backlog.

Record the reviewer's path for the release before: its Keep writes there and `kept_moved.py`
finds that copy. A refutation keeps its reason in the day record and its notes in
`refuted_notes.py`. A retry that passes it removes any older `worth: no` item.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.addons.proposals import heads, item_files, judging, review_findings
from lem.addons.proposals.judgment import PassMade

if TYPE_CHECKING:
    import datetime as dt
    from pathlib import Path

    from lem.addons.proposals import verdicts


type Left = dict[str, list[Path]]
type Closed = tuple[tuple[str, str], ...]


@dataclass(frozen=True, kw_only=True, slots=True)
class Reviewed:
    """The open findings the judge found fixed, each name with its reason, and the review's
    findings to write, with each pass `open` and each of those closed."""

    closed: Closed
    findings: review_findings.Findings


@dataclass(frozen=True, kw_only=True, slots=True)
class Plan:
    """Every verdict checked, the records read, the passes, the review's findings, and the
    refuted items of an older release that a verdict that passes their proposal removes."""

    judged: tuple[judging.Judged, ...]
    records: verdicts.Records
    passes: tuple[PassMade, ...]
    review: Reviewed
    left: Left


def planned(
    folder: Path, state: Path, given: verdicts.VerdictsGiven, today: dt.date
) -> Plan:
    """The plan of the verdicts `given`, read against the records and the review's findings
    of `state` and the items of `folder`; refused at the first verdict that does not hold."""
    every, records = judging.judged_all(state, given)
    taken = item_files.taken_names(folder)
    passes = passed_items(every, taken)
    return Plan(
        judged=every,
        records=records,
        passes=passes,
        review=reviewed(state, given, passes, today),
        left=heads.refuted_items(item_files.backlog_heads(folder)),
    )


def passed_items(
    every: tuple[judging.Judged, ...], taken: set[str]
) -> tuple[PassMade, ...]:
    """Each pass, with the path its record keeps of its item, a name not taken."""
    return tuple(
        PassMade(
            proposal=one.name,
            area=one.said,
            item_path=item_files.recorded(
                item_files.free_name(item_files.stem_of(one.named), taken)
            ),
            harm=one.harm,
            why=one.why,
            again=one.again,
        )
        for one in every
        if one.word == "passed"
    )


def reviewed(
    state: Path,
    given: verdicts.VerdictsGiven,
    passes: tuple[PassMade, ...],
    today: dt.date,
) -> Reviewed:
    """The findings of `fixed` and the `again` of each pass, checked against the review's
    findings of `state` as they are before this verdict, and those findings with each pass
    `open` and each of `fixed` closed."""
    found = review_findings.read(state)
    closed = judging.closed_all(state, given, found)
    judging.came_back(state, passes, found)
    for made in passes:
        found = review_findings.passed(found, made, today)
    for name, reason in closed:
        found = review_findings.fixed(found, name, reason, today)
    return Reviewed(closed=closed, findings=found)
