"""A gap a builder can close, which the merge agent names beside a call (`skills/lem/prompts/
merge.md`, "Decide"): its line in the reply, when it is due for a builder, and the task's one gap
round.

The reply is `Verdict: call.` with no sentence of its own, and on the next line that is not empty
(after the base line on a moved base) `Gap: SENTENCE`. A call with a sentence on its verdict's
line is the owner's, and a `Gap:` line below it is only text of the review. Lem 0.4.3, which
reads no gap, takes the `Gap:` line as the call's why on a base that did not move, as this
release does too: the gap is a key beside the verdict, which keeps its two values.

A gap is due while the task used no gap round and nothing but the call makes the owner merge
(`merge.authority` with no verdict): the task's session runs `lem land gap`, which writes the
round before the builder starts, so that a second gap of the task, a builder that ends with no
commit, or a session that stops after the step, is the owner's wait. No new round and no start
over clears the round.
"""

import re
from typing import TYPE_CHECKING

from lem.model.landing import merge_said
from lem.records.landing.propose import GapRound

if TYPE_CHECKING:
    from lem.model.landing.world import Verb
    from lem.records.base import Moment
    from lem.records.landing.propose import MergeRead
    from lem.records.landing.record import Landing

STEP: Verb = "gap"
GAP = re.compile(r"Gap:\**\s*(.*)", re.IGNORECASE)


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


def round_of(read: MergeRead, now: Moment) -> GapRound:
    """The gap round of the read `read`, which `due` gave, at `now`."""
    # `due` gives only a read that names its gap.
    return GapRound(tip=read.tip, gap=read.gap or "", at=now)  # pragma: no mutate
