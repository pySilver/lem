"""`read`: the review before the pull request, by an agent that did not build the change.

The review holds while the newest answered attempt covers the tip, left no must-fix, and was of
its floor at the least; or once the rounds were used (`review_due.used`), or two attempts in a
row were silent: then the request goes on to the owner, not green. Filed items keep coverage
(`review_cover.filed_since`). See `carry.py` for a clean rebase. The stop after review rounds
that keep leaving a must-fix comes before this row and before the limit of the rounds
(`review_stop.py`, `phases.preparing`); after the owner's answer "merge with the findings
filed", the round it names holds the row, not green, while it covers the tip and meets the
review floor (`stop_merged.chosen`).

Give a later run one short read of its branch output after a failure on a covered tip, which
cuts off earlier verdicts (`green_proof.fenced`), or when no verdict binds what it printed
(`green_proof.unbound`). It reads no diff, so keep it outside the rounds even on a careful task.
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

if TYPE_CHECKING:
    from lem.kernel.errors import Refusal
    from lem.records.record import Record
    from lem.records.red import Red

STEP = "read"
RESOLVED = "a builder resolved a conflict with the base: one read of what it changed"
# The requirement a review of an older tip leaves open (`unmet`).
STALE = "nobody reviewed what changed after it"
LATER_RUN = (
    "a run of the criteria's tests failed on this tip after the review and a later run "
    "passed, or a later run printed what the review did not read: one read of what each test "
    "printed on the branch in it"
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
    """The later run of the criteria's tests whose short read is due (`standing`): a run
    failed on this tip or the checked tip after the newest answered review
    (`green_proof.fenced`), or what a test of it printed is not what that review read
    (`changed`). None otherwise."""
    found = standing(record, world)
    if found is None:
        return None
    red, last = found
    since = green_proof.fenced(record)
    if since is not None and last.at <= since:
        return red
    return red if green_proof.unbound(red, last) else None


def changed(record: Record, world: World) -> Red | None:
    """The later run whose short read is due because a test of it has evidence that no
    verdict of the newest answered review binds (`green_proof.unbound`), failed run or not."""
    found = standing(record, world)
    if found is None:
        return None
    red, last = found
    return red if green_proof.unbound(red, last) else None


def standing(record: Record, world: World) -> tuple[Red, Reviewed] | None:
    """The run on record, when it is on this tip, and the newest answered review, when that
    review leaves the change nothing else (`unmet`), so that no round is due in place of a
    short read. None otherwise."""
    red = record.task.criteria.red
    if red is None or red.inputs.tip != world.tip:
        return None
    answered = [one for one in (record.landing or Landing()).reviews if one.answered]
    if not answered or unmet(record, answered[-1], world):
        return None
    return red, answered[-1]


def renewal(record: Record, world: World) -> bool:
    """Whether an open pull request owes a new round for a short read (`later_run`): after a
    failed run, when its proposal came before it (`green_proof.fenced`), as a later proposal
    came from a round that asked for it; for changed output (`changed`), by the record alone,
    until two silent reads (`later_held`), as an answered read binds the new output. So a
    read nobody answers is not asked round after round."""
    landing = record.landing
    proposed = landing.proposed if landing else None
    if landing is None or proposed is None:
        return False
    since = green_proof.fenced(record)
    failed = since is not None and proposed.at <= since
    if failed and later_run(record, world) is not None:
        return True
    return changed(record, world) is not None and not review_cover.later_held(landing)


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
        proof=green_proof.written(said, record),
        later_run=later.at if later else None,
        out_of_reach=review_said.reached(said),
        at=world.now,
    )
