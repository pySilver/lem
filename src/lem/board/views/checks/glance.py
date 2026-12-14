"""The overview that opens the tab Checks and review (criteria 1 and 2 of
`docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`), made from the task's record when the
board draws the page, in this order:

1. the verdict: the result of the newest run of the checks, its commit and its length (`The checks
   passed on d43245714 in 233 s`), by the one rule of `model/landing/checks_result.py`, so that the
   tab, the checks' tag and the Checks stat cannot disagree on green;
2. the strip: the checks, the newest round of the review with its verdict and what it covered,
   and who merged the change or who merges it: the owner once the merge waits for him (a merge
   review that calls him, a refusal by GitHub or by Lem's rules; `model/owner/merging.py`),
   while his approval stands or a reason of his holds the merge; who asked for a merge that
   GitHub's queue holds; else who acts on the proposal; while the owner's repair at the merge call
   of the proposed tip runs, that nobody merges it, and that a builder makes his repair or that it
   waits for what it should change (`repair_step`);
3. the exceptions in view: a refused run's reason, each command that did not pass, a stop before
   the first command, a must-fix of the newest round, and a proposal that is not green with its
   reasons;
4. the fold: every round of the review and the proposal."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs.names import plural
from lem.board.inputs.task.glance import Flag, Fold, Glance, Step
from lem.board.views import rounds
from lem.board.views.checks import commands, reviews
from lem.board.views.glance import short, word_of
from lem.board.views.reasons import reasons
from lem.model.landing import checks_result, merge_approval, reconcile_queue
from lem.model.owner import merging
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.board.inputs.text import Icon, Look
    from lem.board.views.world import Seen, World
    from lem.records.landing.propose import Proposed
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

# The look, the icon and the step's words of a run's result, by its outcome.
ENDINGS: Mapping[str, tuple[Look, Icon, str]] = MappingProxyType(
    {
        "passed": ("done", "check", "Checks passed"),
        "red": ("bad", "triangle-exclamation", "Checks red"),
        "refused": ("bad", "triangle-exclamation", "Checks refused"),
        "stopped": ("lem", "xmark", "Checks stopped"),
    }
)
NO_RUN = "The checks run when the branch’s turn to land comes"
RUNS = "The checks run now"
# Who merged the change, and who merges it, by who acts.
OWNER = "owner"
MERGED = MappingProxyType(
    {"merger": "The merge agent merged it", OWNER: "You merged it"}
)
MERGES = MappingProxyType(
    {"merger": "The merge agent merges it", OWNER: "You merge it"}
)
FOLD = "Every round of the review, and the proposal"
# The icon of the merge's step.
MERGE_ICON = "code-pull-request"
# The step of the merge while the owner's repair at the merge call of the proposed tip runs
# (`docs/plans/2026-12-14-owner-repair-at-the-merge-gets-its-review.md`, criterion 3), and what
# it waits for: its builder, or his words of what to repair.
REPAIRING = "Nothing merges it while your repair runs"
REPAIRS = "a builder makes your repair, then one review round reads it"
ASKS = "your repair waits for what it should change, in the task's thread"


def glance_of(world: World, seen: Seen, run: checks_result.RunResult | None) -> Glance:
    """The overview of the tab, for the newest run `run` of the task of `seen`."""
    record = seen.record
    look, icon, verdict = verdict_of(record, run)
    return Glance(
        id="checks-glance",
        look=look,
        icon=icon,
        verdict=verdict,
        steps=(checks_step(run), review_step(record), merge_step(seen)),
        flags=(*run_flags(run), *must_fix(record), *not_green(record)),
        reasons=reasons(record, "pr", world.viewer.view, world.viewer.base),
        fold=fold_of(world, record),
    )


def fold_of(world: World, record: Record) -> Fold | None:
    """The fold of the details: every round of the review, then the proposal; None with
    neither."""
    rows = reviews.rows(world, record.landing or Landing())
    proposed = reviews.proposal(world, record)
    folded = (*rows, proposed) if proposed else rows
    if not folded:
        return None
    return Fold(id="checks-more", said=FOLD, count=len(folded), rows=folded)


def verdict_of(
    record: Record, run: checks_result.RunResult | None
) -> tuple[Look, Icon, str]:
    """The verdict line: the result of the run on its commit and in its length, or that the
    checks run now, or have not run yet."""
    if run is None:
        if going(record):
            return "gate", "play", RUNS
        return "quiet", "clock", NO_RUN
    look, icon, _ = ENDINGS[run.outcome]
    said = checks_result.HEADS[run.outcome]
    if run.tip:
        said = f"{said} on `{short(run.tip)}`"
    if run.seconds is not None:
        said = f"{said} in {run.seconds} s"
    return look, icon, said


def going(record: Record) -> bool:
    """Whether a run of the checks goes on: a `checks` span with no end."""
    named = (span for span in record.task.spans if span.name == checks_result.CHECKS)
    return any(span.end is None for span in named)


def checks_step(run: checks_result.RunResult | None) -> Step:
    """The step of the checks: their result, or that they come first."""
    if run is None:
        return Step(label="Checks", sub="before the review")
    look, icon, said = ENDINGS[run.outcome]
    sub = commands.said_of(run)
    return Step(label=said, sub=sub, look=look, icon=icon)


def review_step(record: Record) -> Step:
    """The step of the review: its newest round with its verdict and what it covered."""
    landing = record.landing or Landing()
    reviewed = landing.reviews
    if not reviewed:
        return Step(label="Review", sub="after the checks, before the proposal")
    newest = reviewed[-1]
    verdict = rounds.verdict(newest)
    look: Look = "done" if verdict == "clean" else "bad"
    if verdict == "not reviewed":
        look = "quiet"
    return Step(
        label=f"Review {rounds.head(newest, landing)}: {verdict}",
        sub=covered(newest),
        look=look,
        icon="eye",
        title=rounds.line(newest, landing),
    )


def covered(review: Reviewed) -> str:
    """What a round covered: its kind and the commit it read."""
    kind = rounds.KIND[review.kind]
    return f"{kind}, on `{short(review.tip)}`"


def merge_step(seen: Seen) -> Step:
    """The step of the merge: who merged the change, or who merges it once it is proposed."""
    landing = seen.record.landing
    merged = landing.merged if landing else None
    if merged is not None:
        return Step(
            label=MERGED[merged.by],
            sub=f"on `{short(merged.commit)}`",
            look="done",
            icon=MERGE_ICON,
        )
    status = seen.record.task.status
    if status in {"answered", "dropped"}:
        return Step(label="Not merged", sub=f"the task is {status}")
    proposed = landing.proposed if landing else None
    if proposed is None:
        return Step(label="Merge", sub="after the proposal")
    return repair_step(seen) or merges_step(actor_of(seen, proposed))


def repair_step(seen: Seen) -> Step | None:
    """The step of the merge while the owner's repair at the merge call of the proposed tip
    has not ended (`merging.repairing`): no merge of that tip is anyone's, and a builder makes
    his repair, or the repair waits for his words of what to repair, in his look; None while
    none runs."""
    repair = merging.repairing(seen.merge_look())
    if repair is None:
        return None
    if repair.what is None:
        return Step(label=REPAIRING, sub=ASKS, look="you", icon=MERGE_ICON)
    return Step(label=REPAIRING, sub=REPAIRS, icon=MERGE_ICON)


def merges_step(actor: str) -> Step:
    """The step of who merges the proposed change, in the owner's look when it is he."""
    look: Look = "you" if actor == OWNER else "quiet"
    return Step(label=MERGES[actor], look=look, icon=MERGE_ICON)


def actor_of(seen: Seen, proposed: Proposed) -> str:
    """Who merges the proposed change now, by the merge's own facts: the owner while the merge
    waits for him (`merging.merge_wait`), such as after a merge review that calls him; who asked
    for a merge that GitHub's queue holds (`reconcile_queue.requester`); the owner while his
    approval stands (`merge_approval.stands`), which the board's server merges in his name, or
    while a reason of his holds the merge (`merging.owner_reason`), such as his word that he
    reviews it; else who acts on the proposal."""
    look = seen.merge_look()
    landing = seen.record.landing
    if merging.merge_wait(look) == merging.OWNER:
        return OWNER
    if landing is not None and landing.accepted is not None:
        return reconcile_queue.requester(landing)
    if merge_approval.stands(seen.record).standing is not None:
        return OWNER
    if merging.owner_reason(look) is not None:
        return OWNER
    return proposed.who_acts


def run_flags(run: checks_result.RunResult | None) -> tuple[Flag, ...]:
    """What did not go well in the run: a refused run's reason, each command that did not
    pass, or a stop before the first command."""
    if run is None:
        return ()
    if run.reason:
        return (Flag(said=f"Reason: {run.reason}"),)
    if run.outcome == "stopped" and not run.commands:
        return (Flag(said="Stopped before the first command", look="lem"),)
    return tuple(map(failed_flag, run.failed))


def failed_flag(ran: checks_result.Ran) -> Flag:
    """A command that did not pass: the command and its exit."""
    word = word_of(ran)
    return Flag(said=f"`{ran.command}`: {word}")


def must_fix(record: Record) -> tuple[Flag, ...]:
    """The must-fix findings that the newest round of the review left."""
    landing = record.landing
    if landing is None or not landing.reviews:
        return ()
    newest = landing.reviews[-1]
    must = rounds.counts(newest)[0]
    if not must:
        return ()
    head = rounds.head(newest, landing)
    return (Flag(said=f"The review’s {head} left {must} must-fix"),)


def not_green(record: Record) -> tuple[Flag, ...]:
    """A proposal that is not green, with how many reasons, which the list under it gives."""
    proposed = record.landing.proposed if record.landing else None
    if proposed is None or proposed.green:
        return ()
    count = len(proposed.reasons)
    said = f"Proposed: not green, for {plural(count, 'reason')}" if count else None
    return (Flag(said=said or "Proposed: not green", look="you"),)
