"""What a verdict will write, planned in full before anything is written: each pass with the path
its kept item will get, the review's findings with each pass `open` and each finding the judge
found fixed closed, and one `worth: no` item for each refuted proposal.

A pass writes no item: the owner's Keep writes it at the path the pass names,
`proposal-KIND-DAY-N.md` or the next free name (`item_files.free_name`; the plan of 2026-12-13,
`docs/plans/2026-12-13-periodic-review-one-message.md`, decisions 1 and 2). Each pass takes its own
path, so two passes of one area never share one. The proposal a refuted item names identifies its
file after a cut-off between the item write and the record write. A retry that passes a refuted
proposal removes its refuted item.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.addons.proposals import heads, item_files, item_text, judging, review_findings
from lem.addons.proposals.judgment import Against, PassMade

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
    """Every verdict checked, the records read, the passes, the review's findings, the refuted
    items to write with their texts, and the refuted items a verdict that passes their proposal
    removes."""

    judged: tuple[judging.Judged, ...]
    records: verdicts.Records
    passes: tuple[PassMade, ...]
    review: Reviewed
    against: tuple[tuple[Against, str], ...]
    left: Left


def planned(
    folder: Path, state: Path, given: verdicts.VerdictsGiven, today: dt.date
) -> Plan:
    """The plan of the verdicts `given`, read against the records and the review's findings
    of `state` and the items of `folder`; refused at the first verdict that does not hold."""
    every, records = judging.judged_all(state, given)
    taken = item_files.taken_names(folder)
    passes = passed_items(every, taken)
    left = heads.refuted_items(item_files.backlog_heads(folder))
    return Plan(
        judged=every,
        records=records,
        passes=passes,
        review=reviewed(state, given, passes, today),
        against=refuted_items(every, today, left, taken),
        left=left,
    )


def passed_items(
    every: tuple[judging.Judged, ...], taken: set[str]
) -> tuple[PassMade, ...]:
    """Each pass, with the path its item will get, a name not taken."""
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


def refuted_items(
    every: tuple[judging.Judged, ...],
    today: dt.date,
    left: Left,
    taken: set[str],
) -> tuple[tuple[Against, str], ...]:
    """The `worth: no` item of each refuted proposal, with its text."""
    refuted = (one for one in every if one.word == "refuted")
    return tuple(refuted_item(one, today, left, taken) for one in refuted)


def refuted_item(
    one: judging.Judged, today: dt.date, left: Left, taken: set[str]
) -> tuple[Against, str]:
    """The item of one refuted proposal: the one a cut-off verdict left, else at a name not
    taken; and its text."""
    found = left.get(one.name)
    name = found[0].name if found else fresh_name(one, taken)
    text = item_text.refuted_text(one.name, one.proposal, one.said, today)
    return Against(proposal=one.name, path=item_files.recorded(name)), text


def fresh_name(one: judging.Judged, taken: set[str]) -> str:
    """A name not taken for a refuted proposal's item, from its move."""
    stem = item_files.slug_of(one.proposal.move) or "refuted"
    return item_files.free_name(stem, taken)
