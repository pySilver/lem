"""Jev's read of a finding called under the bar (`model/landing/propose_jev.py`): ask once
about each, keep each answer before the next call, and refuse one Jev reads as over the bar.
`file` asks through `asked_once` before its commit (`app/landing/filing.py`), keyed by the
defect as the review wrote it, so that each round's sighting of one defect shares one read; the
review's read asks through `before_review` before the review reads the tip
(`app/landing/jev_items.py`), under the key `propose` reads, so `propose` finds that read and does
not ask again."""

from dataclasses import replace as with_record
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import jev_reads, judge_same
from lem.model.landing import jev_stops, propose_jev
from lem.ports import judge as jev
from lem.records.landing.review import JevRead

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.records.base import Moment
    from lem.records.record import Record

type Words = dict[str, JevRead]
type Findings = tuple[propose_jev.Asked, ...]


def ask(judge: jev.Judge | None, finding: propose_jev.Asked, at: Moment) -> JevRead:
    """Jev's word on one finding."""
    if judge is None:
        return JevRead(key=finding.key, at=at, not_asked="off in the settings")
    found = finding.defect
    defect = jev.Defect(where=found.where, title=found.title, what=found.what)
    said = judge.over_bar(defect)
    if isinstance(said, jev.NotAsked):
        return JevRead(key=finding.key, at=at, not_asked=said.why)
    return JevRead(key=finding.key, at=at, score=said.score)


def gathered(
    context: Context, findings: Findings, judge: jev.Judge | None
) -> tuple[Context, Words]:
    """Ask once about each finding and save each answer before the next call."""
    reads: Words = {}
    for known in jev_reads.of(context.record):
        if known.path is None:
            reads[known.key] = known
    for finding in findings:
        if finding.key in reads:
            continue
        said = ask(judge, finding, context.world.now)
        context = with_record(
            context,
            record=jev_reads.kept_all(context, (*jev_reads.of(context.record), said)),
        )
        reads[said.key] = said
    return context, reads


def stop(
    context: Context, over: dict[propose_jev.Asked, float], stops: jev_stops.Stops
) -> None:
    """Keep which findings stopped the step before giving the refusal."""
    keys = {one.key for one in over}
    reads = []
    for one in jev_reads.of(context.record):
        if one.path is None and one.key in keys:
            reads.append(replace(one, refused=True))
        else:
            reads.append(one)
    jev_reads.kept_all(context, tuple(reads))
    raise stops.refuses(
        context.record.task.slug,
        {finding.label: score for finding, score in over.items()},
    )


def asked_once(context: Context, findings: Findings) -> tuple[Context, Words]:
    """Jev's read of each finding, asked once, through the judge when the team sends a
    finding's text to Jev (`judge_same.sends`), and kept in the record before the next call."""
    judge = (
        context.ports.judge
        if findings and judge_same.sends(context.workspace.checkout)
        else None
    )
    return gathered(context, findings, judge)


def checked(
    context: Context, findings: Findings, stops: jev_stops.Stops
) -> tuple[Context, Words]:
    """Jev's read of each finding, asked once, or the refusal of `stops` for the findings it
    stops."""
    context, reads = asked_once(context, findings)
    over = {
        one: score
        for one in findings
        if (score := stops.blocks(one, reads[one.key])) is not None
    }
    if over:
        stop(context, over, stops)
    return context, reads


def read(context: Context, findings: Findings) -> tuple[Words, Record]:
    """Check the saved verdicts against the findings as they stand on this proposal."""
    context, reads = checked(context, findings, jev_stops.AT_PROPOSE)
    return {one.label: reads[one.key] for one in findings}, context.record


def before_review(context: Context, findings: Findings) -> Context:
    """Jev's read of each item, before the review reads the tip: refused once for an item
    over the bar, and again while it gives no reason."""
    context, _ = checked(context, findings, jev_stops.BEFORE_REVIEW)
    return context
