"""`read`: the review before the pull request, by an agent that did not build the change
(`landing.md` C, row 5; D, review coverage).

The review holds while the newest answered attempt covers the tip, left no must-fix, and was of
its floor at the least; or once two rounds were used, or two attempts in a row were silent:
then the request goes on to the owner, not green. It covers the tip it read, and the commits
`file` made after it, which only add the backlog items of its defects (`Checked.items_after`,
or `Landing.filed` after a new run of the checks: `review_cover.filed_since`).
The carry over a clean rebase is `model/landing/carry.py`'s, which the step `land-base` builds.
The stop after review rounds that keep leaving a must-fix comes before this row and before the
limit of two rounds (`review_stop.py`, `phases.preparing`); after the owner's answer "merge with
the findings filed", the round it names holds the row, not green, while it covers the tip and
meets the review floor (`stop_merged.chosen`).

After a run of the criteria's tests failed on the tip, or on the checked tip that this one only
adds items to, a later run on this tip that holds gets one short read of what it printed on the
branch (`later_run`): the review on record covered the change, and its verdicts bind no run after
the failure (`green_proof.fenced`). That read is kept apart from the rounds as the read of a
resolution is, and is one read in a careful request too, since it reads no diff. An open pull
request gets a new round for it (`phases.pending`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.model.landing import (
    careful,
    careful_words,
    green_proof,
    review_cover,
    review_due,
    review_form,
    review_outside,
    review_said,
)
from lem.model.landing.front_stop import since as stop_since
from lem.model.landing.review_must import findings as must_findings
from lem.model.landing.review_must import refused as must_refused
from lem.model.landing.stop_merged import answered as merge_answered
from lem.model.landing.stop_merged import chosen
from lem.model.landing.world import Due, Held, World
from lem.records.landing.record import Landing
from lem.records.landing.review import Reviewed
from lem.records.red import Proved

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal
    from lem.records.record import Record
    from lem.records.red import Red

STEP = "read"
RESOLVED = "a builder resolved a conflict with the base: one read of what it changed"
# The requirement a review of an older tip leaves open (`unmet`).
STALE = "nobody reviewed what changed after it"
LATER_RUN = (
    "a run of the criteria's tests failed on this tip after the review, and a later run "
    "passed: one read of what each test printed on the branch in it"
)


def newest(landing: Landing) -> Reviewed | None:
    """The newest attempt, when some reviewer answered it. None while the newest attempt is
    one nobody answered: a review was due after the last answered one, so that one clears
    nothing, and the request goes on as not reviewed (`land.due_of` on `main`)."""
    found = landing.reviews[-1] if landing.reviews else None
    return found if found is not None and found.answered else None


def must_fix(review: Reviewed) -> int:
    """How many must-fix the review found."""
    return review.counts.must_fix


def unmet(record: Record, review: Reviewed | None, world: World) -> tuple[str, ...]:
    """What the newest answered review leaves open for the change as it is now."""
    if review is None:
        return ("no review read the change yet",)
    landing = record.landing or Landing()
    least = review_due.floor(
        record,
        careful.reasons(record, careful.Edits(), world.feature),
        accepted=review if merge_answered(landing) == review else None,
    )
    left = (
        f"the last one left {must_fix(review)} must-fix" if must_fix(review) else None,
        None if review_cover.covers(review, landing, world) else STALE,
        review_cover.too_small(review, landing, least),
    )
    return tuple(reason for reason in left if reason)


def later_run(record: Record, world: World) -> Red | None:
    """The later run of the criteria's tests whose short read is due: it holds on this tip,
    after a run failed on it or on the checked tip after the newest answered review
    (`green_proof.fenced`), and that review leaves the change nothing else (`unmet`), so that
    no round is due in its place. None otherwise."""
    since = green_proof.fenced(record)
    red = record.task.criteria.red
    if since is None or red is None or red.inputs.tip != world.tip:
        return None
    answered = [one for one in (record.landing or Landing()).reviews if one.answered]
    if not answered:
        return None
    last = answered[-1]
    if last.at > since or unmet(record, last, world):
        return None
    return red


def renewal(record: Record, world: World) -> bool:
    """Whether an open pull request owes a new round for the short read of a later run
    (`later_run`): its proposal came before the failed run (`green_proof.fenced`), so no round
    gave that read yet. A proposal after the failure came from a round that asked for it, and
    owes none, so that a read nobody answers is not asked round after round."""
    since, landing = green_proof.fenced(record), record.landing
    proposed = landing.proposed if landing else None
    if since is None or proposed is None or proposed.at > since:
        return False
    return later_run(record, world) is not None


def holds(record: Record, world: World) -> Held | Due:
    """Whether a review covers the change as it is now, or the request goes on without one."""
    landing = record.landing or Landing()
    return kept_apart(record, landing, world) or rounds(record, landing, world)


def kept_apart(record: Record, landing: Landing, world: World) -> Held | Due | None:
    """The read kept apart from the rounds, when one is due: of a conflict's resolution, or the
    short read of a later run's output (`later_run`). None when neither is."""
    if review_due.resolution_due(landing, world) is not None:
        return review_cover.resolution_held(landing) or Due(step=STEP, why=RESOLVED)
    if later_run(record, world) is not None:
        return review_cover.later_held(landing) or Due(step=STEP, why=LATER_RUN)
    return None


def rounds(record: Record, landing: Landing, world: World) -> Held | Due:
    """Whether the newest answered round covers the change as it is now, or the request goes
    on without one."""
    left = unmet(record, newest(landing), world)
    if not left:
        return Held(why="the newest review covers this change, with no must-fix")
    merged = chosen(record, world)
    if merged is not None:
        # The answer covers the must-fix of this round. The review floor still holds.
        if len(left) == 1:
            return merged
        return Due(step=STEP, why=left[-1])
    floor = "full" if careful_words.after_proposal(record) else None
    gone = review_cover.gone_on(
        review_due.after_merge(landing),
        left,
        floor=floor,
        stop=stop_since(record),
    )
    return gone or Due(step=STEP, why=left[0])


def floor_of(record: Record, world: World, facts: review_due.Facts) -> review_due.Floor:
    """The floor of the review that is due: a conflict's resolution, the short read of a
    later run's output, which is one read, or the change."""
    if short(record, world) is not None:
        return review_due.Floor(kind="read", why=LATER_RUN)
    landing = record.landing or Landing()
    resolution = review_due.resolution_due(landing, world) is not None
    return review_due.floor(record, facts.careful, resolution=resolution)


def short(record: Record, world: World) -> Red | None:
    """The later run whose short read the review that is due is; None for the read of a
    resolution and for a review of the change."""
    landing = record.landing or Landing()
    if review_due.resolution_due(landing, world) is not None:
        return None
    return later_run(record, world)


def refused(
    record: Record,
    world: World,
    said: review_said.Said,
    facts: review_due.Facts,
    *,
    early: bool = False,
) -> Refusal | None:
    """Why this change cannot take the review. Only the verdicts on the tests wait for
    the checks. The early read must account for its own lowered bars and must-fix."""
    slug = record.task.slug
    recorded = tuple(review.attempt for review in (record.landing or Landing()).reviews)
    # The start and checks must hold before read is due.
    tip = world.tip or ""  # pragma: no mutate
    checks = (
        partial(review_form.attempt_refused, said, len(recorded) + 1, recorded),
        partial(review_form.tip_refused, said.tip, tip, slug),
        partial(review_form.under_floor, said, floor_of(record, world, facts), slug),
        partial(
            review_form.call_refused,
            said,
            slug,
            short=short(record, world) is not None,
        ),
        partial(review_form.names_refused, said),
        partial(
            review_outside.refused, said, facts.folder, facts.at_base | facts.elsewhere
        ),
        partial(review_form.bar_refused, said, slug),
    )
    found = next(filter(None, (check() for check in checks)), None)
    if found is None and not early:
        found = green_proof.refused(said, record)
    return found or must_refused(said)


def decide(
    record: Record, world: World, said: review_said.Said, facts: review_due.Facts
) -> Refusal | Reviewed:
    """The review attempt to record for the tip now, or why it is refused."""
    found = refused(record, world, said, facts)
    if found is not None:
        return found
    landing = record.landing or Landing()
    later = short(record, world)
    apart = later is not None or review_due.resolution_due(landing, world) is not None
    outside = review_outside.findings(said)
    return Reviewed(
        attempt=said.attempt,
        tip=said.tip,
        of="resolution" if apart else "change",
        scope="resolution" if apart else "whole",
        floor=floor_of(record, world, facts).kind,
        kind=said.kind,
        careful=said.careful,
        careful_why=said.careful_why,
        answered=said.answered,
        silent=review_said.kept(said.silent),
        ran=review_said.kept(said.ran),
        left_out=review_said.kept(said.left_out),
        findings=outside,
        counts=review_said.counts(said),
        must=must_findings(said),
        to_file=tuple(finding.id for finding in outside),
        lowered=review_said.kept(said.lowered),
        bar_listed=bool(said.answered) and said.lowered is not None,
        proof=tuple(
            Proved(evidence=one.evidence, shows=one.shows, why=one.why)
            for one in said.proof
        ),
        later_run=later.at if later else None,
        out_of_reach=review_said.reached(said),
        at=world.now,
    )
