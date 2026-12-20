"""When a review of the draft covers the final proposal.

Keep the reviewer's actual report and time. A base move, later commit, unanswered
source or missing proof still needs the separate read. Owner holds take precedence.
"""

from typing import TYPE_CHECKING

from lem.model.landing import green_proof, merge_findings, merge_said, review
from lem.model.landing.propose_facts import small
from lem.records.landing.propose import MergeRead
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import PullSeen, World
    from lem.records.landing.propose import Proposed
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record


def clean(read: Reviewed) -> bool:
    """The reviewer answered for the whole change, including the test evidence."""
    if read.of != "change" or read.scope != "whole" or read.careful is not False:
        return False
    if not read.answered or read.silent or read.must or read.findings:
        return False
    return not any(
        (read.counts.must_fix, read.counts.should, read.lowered, read.out_of_reach)
    )


def current(landing: Landing, world: World, pull: PullSeen) -> bool:
    """Require the same draft, checked revision and base. Carry no earlier owner call."""
    draft, checked = landing.draft, landing.checked
    if not draft or not checked or not pull.draft or pull.state != "open":
        return False
    if (pull.number, pull.url) != (draft.number, draft.url):
        return False
    if pull.base != world.rules.base or pull.behind or checked.outcome != "passed":
        return False
    if not (draft.tip == pull.head == checked.tip == world.tip):
        return False
    holds = (checked.not_covered, landing.reads, landing.standing, landing.gap_round)
    # A start-over reuses attempt numbers. A late reply can name the same
    # attempt, draft and tip, so only the first landing round can use it alone.
    return (
        landing.round == 1
        and draft.base == checked.base == world.base
        and not any(holds)
    )


def proof(record: Record, landing: Landing) -> tuple[Reviewed, str, str] | None:
    """Bind the evidence to the report, pushed tip and criteria in the brief."""
    draft, last = landing.draft, review.newest(landing)
    if not draft or not draft.evidence or not last or not clean(last):
        return None
    if not last.review or draft.review != last.review:
        return None
    digest = draft.criteria_digest
    if last.tip != draft.tip or digest != green_proof.criteria_digest(record.task):
        return None
    report = merge_findings.report(record, draft.evidence, moved=False)
    if merge_said.verdict_of(report) != "merge":
        return None
    return last, draft.evidence, digest


def covered(
    record: Record, world: World, proposal: Proposed, pull: PullSeen | None
) -> MergeRead | None:
    """A positive, located result from the actual PR review can serve both roles."""
    landing = record.landing or Landing()
    if not pull or not small(record) or not current(landing, world, pull):
        return None
    if not proposal.green or proposal.careful or proposal.who_acts != "merger":
        return None
    found = proof(record, landing)
    if not found:
        return None
    last, evidence, digest = found
    return MergeRead(
        tip=pull.head,
        base=world.base,
        base_tree=world.base_tree,
        by=", ".join(last.answered),
        review=last.review or "",
        at=last.at,
        verdict="merge",
        why=evidence,
        criteria_digest=digest,
    )
