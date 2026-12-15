"""The Markdown of one told send (`told_files.py`), the record of a day's runs for agents (the plan
of 2026-12-13, `docs/plans/2026-12-13-periodic-review-one-message.md`, decision 5): a title, a head
that says what the file holds, then a line for each run it tells that proposed nothing, and in a
retro's file the line of builder decisions of each run it tells, each under its own moment, then
for each proposal its Lem heading, its area, its move, body, source and place, and the judge's
verdict. A pass carries its harm, the judge's line of why, the line that says it came back after
the work from a finding he kept landed when it did (`review_again.py`), and its state in the
owner's review (`review_findings.py`), with the path its item gets at his Keep; a pass that the
release before wrote, which the review does not hold, carries the Backlog item it became, as
then. A refuted proposal gets no item (`planning.py`), and its line says so.

Each text that a run or the judge wrote is quoted, `> ` before each of its lines and a blank line
after it, so that no heading, list or fence of its Markdown is one of the file, and no line of
Lem's runs on into the quote.
"""

from types import MappingProxyType
from typing import TYPE_CHECKING

import msgspec

from lem.addons.proposals import names, told_files
from lem.addons.proposals.item_files import kept_path
from lem.addons.proposals.review_findings import Findings
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.addons.proposals.record import (
        DayRecord,
        Dropped,
        Kind,
        Passed,
        Proposal,
        Refuted,
    )
    from lem.addons.proposals.review_findings import Finding

WHOSE: MappingProxyType[Kind, str] = MappingProxyType(
    {"night": "The night's", "retro": "The retro's"}
)
# The first part of every told file, under its title.
HEAD = (
    "The record of the runs for agents: each proposal not told before, with the judge's "
    "verdict, and for a pass its harm from 1 to 5 and its state in the owner's review; a line "
    "for each run that proposed nothing; and, for a retro, the count of builder decisions of "
    "each run it tells. The owner keeps or drops a pass in the review of the repository, not on "
    "this file."
)
# What the title says a file holds: its proposals, or with none the retro's count, or the runs.
PROPOSALS = "proposals"
COUNTED = "count of builder decisions"
RUNS = "runs"


class Known(Frozen, frozen=True, kw_only=True):
    """What the verdicts of a told file read beside its record: the `worth: no` item that a
    release before wrote for a refuted proposal, by its name, the review's findings, and the
    line of each finding that came back, by its name."""

    refuted: dict[str, str]
    found: Findings
    came: dict[str, str] = msgspec.field(default_factory=dict)


def quoted(text: str) -> str:
    """`text` as a quote: `> ` before each line, `>` alone on an empty one."""
    lines = text.strip().splitlines() or [""]
    return "\n".join(f"> {line}".rstrip() for line in lines)


def what_of(numbers: tuple[int, ...], lines: tuple[str, ...]) -> str:
    """What the title of a file of the proposals `numbers` and the run lines `lines` says it
    holds."""
    if numbers:
        return PROPOSALS
    if told_files.counted_in("\n".join(lines)):
        return COUNTED
    return RUNS


def title_of(stem: told_files.Stem, what: str) -> str:
    """The title of the told file: whose `what` (`PROPOSALS`, `COUNTED` or `RUNS`), their day,
    and the send after the first."""
    whose = WHOSE[stem.kind]
    title = f"{whose} {what} of {stem.day}"
    return title if stem.send == 1 else f"{title}, part {stem.send}"


def refuted_of(name: str, refuted: Refuted, refuted_items: dict[str, str]) -> str:
    """The verdict of the refuted proposal `name`, its reason quoted, and that it has no item;
    the `worth: no` item a release before wrote for it, when one is still there."""
    kept = refuted_items.get(name)
    where = (
        f"`{kept}`, decided against"
        if kept
        else "none, since a refuted proposal gets no Backlog item"
    )
    reason = quoted(refuted.reason)
    return f"Verdict: refuted on {refuted.day}, because:\n\n{reason}\n\nItem: {where}."


def filed_of(passed: Passed, dropped: Dropped | None) -> str:
    """The verdict of a pass that the release before wrote, with the Backlog item it became,
    and the owner's drop of that item when he dropped it."""
    drop = f" The owner dropped it on {dropped.day}." if dropped else ""
    return (
        f"Verdict: filed on {passed.day} as an item of `{passed.area}`.\n\n"
        f"Item: `{passed.item_path}`.{drop}"
    )


def state_of(passed: Passed, finding: Finding, dropped: Dropped | None) -> str:
    """The pass's state in the owner's review, as the told file is written."""
    if dropped is not None:
        return f"Review: the owner dropped it on {dropped.day}."
    match finding.state:
        case "open":
            return (
                f"Review: open since {finding.passed_on}, waiting for the owner's Keep or "
                f"Drop; his Keep writes its item at `{kept_path(passed.item_path)}`."
            )
        case "fixed":
            day = finding.days.get("fixed", finding.passed_on)
            reason = quoted(finding.reason or "")
            return f"Review: fixed on {day}, because:\n\n{reason}"
        case "kept":
            day = finding.days.get("kept", finding.passed_on)
            path = finding.item_path or kept_path(passed.item_path)
            return f"Review: the owner kept it on {day}, as the item `{path}`."
        case "dropped":
            day = finding.days.get("dropped", finding.passed_on)
            return f"Review: the owner dropped it on {day}."


def passed_of(
    passed: Passed, finding: Finding, dropped: Dropped | None, came: str | None = None
) -> str:
    """The verdict of a pass the review holds: its area, its harm with the judge's line of
    why, the line `came` when it came back, and its state in the review."""
    why = quoted(finding.why)
    review = state_of(passed, finding, dropped)
    back = "" if came is None else f"{came}\n\n"
    return (
        f"Verdict: passed on {passed.day}, in the area `{passed.area}`.\n\n"
        f"Harm: {finding.harm} of 5, because:\n\n{why}\n\n{back}{review}"
    )


def verdict_of(
    record: DayRecord,
    number: int,
    refuted_items: dict[str, str],
    found: Findings | None = None,
    came: str | None = None,
) -> str:
    """The judge's verdict on proposal `number` of `record`: a refute with its reason, a pass
    with its harm, the line `came` when it came back, and its review state when `found` holds
    its finding, else the item it became, with the owner's drop when he dropped it."""
    name = names.name_of(record.kind, record.date, number)
    refuted = next((one for one in record.refuted if one.number == number), None)
    if refuted is not None:
        return refuted_of(name, refuted, refuted_items)
    passed = next(one for one in record.passed if one.number == number)
    dropped = next((one for one in record.dropped if one.number == number), None)
    finding = None if found is None else found.of(name)
    if finding is None:
        return filed_of(passed, dropped)
    return passed_of(passed, finding, dropped, came)


def section_of(record: DayRecord, proposal: Proposal, known: Known) -> str:
    """The part of one proposal: its heading, its texts quoted, and its verdict."""
    name = names.name_of(record.kind, record.date, proposal.number)
    parts = (
        told_files.heading_of(name),
        f"Area: `{proposal.area}`",
        quoted(proposal.move),
        quoted(proposal.body),
        "Source:",
        quoted(proposal.source),
        "Where it would change:",
        quoted(proposal.where),
        verdict_of(
            record, proposal.number, known.refuted, known.found, known.came.get(name)
        ),
    )
    return "\n\n".join(parts)


def text_of(
    stem: told_files.Stem,
    record: DayRecord,
    numbers: tuple[int, ...],
    lines: tuple[str, ...],
    known: Known,
) -> str:
    """The told file of the proposals `numbers` of `record`, each of which has a verdict, with
    the run lines `lines` above them (`told_files.nothing_of`, `told_files.counted_of`), and
    their verdicts from `known`."""
    title = title_of(stem, what_of(numbers, lines))
    parts = [f"# {title}\n\n{HEAD}", *lines]
    shown = (one for one in record.proposals if one.number in numbers)
    parts.extend(section_of(record, one, known) for one in shown)
    return "".join(("\n\n".join(parts), "\n"))
