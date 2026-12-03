"""A gap a builder can close, which the merge agent names beside a call (`skills/lem/prompts/
merge.md`, "Decide"): its line in the reply, when it is due for a builder, and the task's one gap
round.

The reply is `Verdict: call.` with no sentence of its own, and on the next line that is not empty
(after the base line on a moved base) `Gap: SENTENCE`. A call with a sentence on its verdict's
line is the owner's, and a `Gap:` line below it is only text of the review. Lem 0.4.3, which
reads no gap, takes the `Gap:` line as the call's why on a base that did not move, as this
release does too: the gap is a key beside the verdict, which keeps its two values.

A gap reaches a builder only in a careful change (`merge_careful.careful`); in any other a call
with a gap is the owner's, as any call. There, a gap is due while the task used no gap round
and nothing but the call makes the owner merge (`merge.authority` with no verdict): the task's
session runs `lem land gap`, which writes the round and starts the span of its builder, before
the builder starts. The gap stays the session's while that span is open and the read is still
the one the round was made of: the builder works on that tip. When its span ends with no
commit, or a second gap of the task comes, it is the owner's wait. No new round and no start
over clears the round. While the round is on the proposed tip, no read of that tip that says merge
lets the merge agent merge it (`held`): only a read of the builder's fix, on a new tip, or the
owner's own merge ends the hold.
"""

import re
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.model.landing import merge_careful, merge_said
from lem.model.landing.world import Due, Verb
from lem.model.task import span_forms, spans
from lem.records.landing.propose import GapRound
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.records.base import Moment
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record
    from lem.records.task import Task

STEP: Verb = "gap"
# The job of the gap round's builder, whose span `lem land gap` starts.
BUILDER = span_forms.GAP_JOB
GAP = re.compile(r"Gap:\**\s*(.*)", re.IGNORECASE)
HELD = "the merge agent named a gap on this tip, and no read of the builder's fix is on record"
NAMED = (
    "the merge agent names a gap a builder can close: the builder closes it once, and a "
    "fresh merge agent reads the new tip"
)


def gap_of(reply: str, *, moved: bool) -> str | None:
    """The gap that a bare `Verdict: call.` names on the next line (on a `moved` base, the
    line after the base line), its sentence past the label; None for a merge, a call with a
    sentence of its own, or no `Gap:` line with a sentence there."""
    lines = merge_said.lines_of(reply)
    if merge_said.verdict_of(reply) != "call":
        return None
    said = merge_said.VERDICT.sub("", lines[0], count=1)
    if said.lstrip(merge_said.TRIM):
        return None
    below = lines[2:] if moved else lines[1:]
    found = GAP.match(below[0]) if below else None
    if found is None:
        return None
    return found.group(1).strip().strip("*").strip() or None


def due(landing: Landing, read: MergeRead | None) -> MergeRead | None:
    """The read `read` (the newest settled read of the proposed tip on the base as it is now,
    `mergeread.latest`) when it is a call that names a gap and the task used no gap round
    yet; else None. Its caller adds that nothing but the call makes the owner merge."""
    if landing.gap_round is not None or read is None or read.verdict != "call":
        return None
    return read if read.gap else None


def closing(landing: Landing, read: MergeRead | None, task: Task) -> bool:
    """Whether the builder of the task's gap round still works: the round was made of the
    read `read` (the newest settled read, as `due` takes it), a call that names a gap on the
    round's tip, and the span of the builder of the close of a gap is open on `task`. Its
    caller adds that nothing but the call makes the owner merge."""
    made = landing.gap_round
    if made is None or read is None or read.gap is None:
        return False
    builder = spans.open_at(task.spans, "builder", BUILDER)
    return read.tip == made.tip and builder is not None


def held(landing: Landing, read: MergeRead | None) -> bool:
    """Whether the task's gap round holds the merge that `read` says: the round was made on
    the proposed tip, and `read` of that tip says merge. Such a read is no read of the
    builder's fix: one of an earlier base, which a base that went back to its tree selects
    again (`mergeread.latest`), or one made after the round with no new tip."""
    made, proposed = landing.gap_round, landing.proposed
    if made is None or proposed is None or read is None:
        return False
    return made.tip == proposed.tip and read.verdict == "merge"


def session_step(record: Record, read: MergeRead | None) -> Due | None:
    """The step of the task's session while the gap that `read` names is its own: `lem land
    gap` while the gap is due, and the wait while its builder works (`closing`); None when the
    gap is not the session's, and always outside a careful change (`merge_careful.careful`).
    Its caller adds that nothing but the call makes the owner merge."""
    if not merge_careful.careful(record):
        return None
    landing = record.landing or Landing()
    gap = due(landing, read)
    if gap is not None:
        return Due(step=STEP, why=f"{NAMED}: {gap.gap}")
    if not closing(landing, read, record.task):
        return None
    slug, job = record.task.slug, BUILDER
    said = (
        f"a builder closes the gap the merge agent named; when it replies with a commit, "
        f"lem land next {slug} names the new round: run lem land start {slug} first, and "
        f'only then lem task span {slug} builder end --job "{job}"; when it committed '
        f"nothing, end the span first, then do what lem land next {slug} names"
    )
    return Due(step="wait", why=said)


def round_of(read: MergeRead, now: Moment) -> GapRound:
    """The gap round of the read `read`, which `due` gave, at `now`."""
    # `due` gives only a read that names its gap.
    return GapRound(tip=read.tip, gap=read.gap or "", at=now)  # pragma: no mutate


def begun(record: Record, *, gap_round: GapRound) -> Record:
    """The record with the gap round, and the start of the span of its builder at the round's
    moment, the one write of `lem land gap`."""
    landing = replace(record.landing or Landing(), gap_round=gap_round)
    given = span_forms.Given(name="builder", edge="start", job=BUILDER)
    return spans.started(replace(record, landing=landing), given, gap_round.at)
