"""What `lem land read SLUG` gives the review agent: the review that is due, its floor and why,
the facts of the change, the reviews before it, and its inputs, with nothing of the builder's
reasoning (`land.cmd_read` on `main`, its output with no record). The brief is published as
`reviews/read-N-DIGEST.json` in the task's folder, N being the attempt, and the agent reads it as
`prompts/review.md` says; a feature's brief holds what its review reads beside it, which
`prompts/feature-review.md` says (`review_feature.py`). The base's backlog items and those of
other open tasks' branches go beside it, in `reviews/lists-DIGEST.json`, which the brief names:
the agent reads the brief whole, and it needs these lists only for the `open` of a should or of a
defect outside the change (`prompts/review.md`, step 5); 65 briefs held 2,620,491 characters of
them (four-token-cuts-with-no-trial, `token-report/report.md`, 2026-12-11). Each line the change
removes, by file, goes beside it too, in `reviews/removed-DIGEST.json`, which the brief names:
the 466 removed rows of one change are some thousands of lines (unmeasured estimate), and the
brief stays its size (`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, rule D). One
function writes every file beside a brief (`beside`), for the review's brief and for the early
read's (`early_brief.py`), so that the path either names is a file that is there.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    feature_brief,
    propose_seen,
    review_early,
    review_facts,
    review_feature,
    review_proof,
)
from lem.kernel import files
from lem.model.landing import early_taken, review, review_due
from lem.model.landing.repair_list import Repair
from lem.ports.git_changes import Gone, Removed
from lem.records.base import Frozen, Moment
from lem.records.landing.record import Landing
from lem.records.landing.review import Reviewed
from lem.records.landing.start import Resolution

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.records.red import Red


# How many changed lines one reader takes as one piece; a larger change is read task by task,
# in the plan's own cuts. A guess (2026-11-15), not a measurement (`READ_AT` on `main`).
READ_AT = 800
RANGE_DIFF = "git range-diff {0}..{1} {2}..{3}"
# The characters of the digest that names a published brief.
SHORT = 12
# The folder of the project's review tool, where it keeps each profile and lens.
REVIEW_TOOL = ".revmux"
# Where the review agent writes its record, in the task's folder, by the attempt.
RECORD = "reviews/review-{0}.json"
# The backlog's lists beside the brief, in the task's folder, by their digest: the same lists
# in a later attempt are the same file.
LISTS = "reviews/lists-{0}.json"
# Each line the change removes, by file, beside the brief in the task's folder, by its digest.
REMOVED = "reviews/removed-{0}.json"


class Lists(Frozen, frozen=True, kw_only=True):
    """The backlog items a reviewer reads only for an `open`: the base's items (`backlog`) and
    the items other open tasks' branches add, each with its task, its `open` and its whole text
    (`elsewhere`)."""

    backlog: tuple[review_facts.Seen, ...] = ()
    elsewhere: tuple[review_facts.Seen, ...] = ()


class Inputs(Frozen, frozen=True, kw_only=True):
    """What a reviewer gets: the owner's words as he gave them (the record's `ask`) and the
    request, the plan or the criterion's file, the range and the worktree, the topics, the
    items the branch adds, the lines of the report's `## Seen, not filed` that carry `under:`
    (`seen`: a defect a builder or the polish pass saw and gave no item), the path of the file
    of the base's items and of those other open tasks' branches add (`lists`, null when both
    are empty), each path the change deleted or moved (`gone`), the path of the file of each
    line the change removes, by file (`removed`, null when it removes none), each block of a
    repair's list in the messages of the range's commits, oldest first, with its commit
    (`repairs`, `model/landing/repair_list.py`), which the round checks place by place, the
    review tool's folder, the load the owner approved (`load_part.py`), read as a criterion,
    and each test of the proof on record with the files laid over the base that the branch
    changed (`review_proof.py`).
    The file of `removed` lists each removed line of every file, a deleted file whole and a file
    git diffs as binary by its path with no lines, from git alone with no pattern of paths; the
    reviewer still tells which of them are tests and judges each one, as it finds each other
    lowered bar in the diff (`prompts/review.md`, step 7)."""

    ask: str
    request: str | None = None
    plan: str | None = None
    range: str
    rules: str
    worktree: str
    topics: tuple[str, ...] = ()
    filed: tuple[review_facts.Seen, ...] = ()
    seen: tuple[str, ...] = ()
    lists: str | None = None
    gone: tuple[Gone, ...] = ()
    removed: str | None = None
    repairs: tuple[Repair, ...] = ()
    review: str = REVIEW_TOOL
    load: str | None = None
    proof: tuple[review_proof.Proven, ...] = ()
    overlaid: tuple[str, ...] = ()


class Brief(Frozen, frozen=True, kw_only=True):
    """The review that is due: its attempt and round, the tip it reads, its floor and why, the
    kinds, each reason the request is careful, the track, the plan's tasks, the change's lines
    and whether it is read in parts, a conflict's resolution, the moment of the later run of the
    criteria's tests whose output a short read reads (`later_run`, after a run on the same tip
    or the checked tip failed; `prompts/review.md`, step 1), the reviews before it, the inputs,
    where the record goes, for a feature what its review reads beside them, and on the fast
    track the early read it takes (`early`: its answer, its run, and that run's tip and base,
    `review_early.py`), null when none counts, which the JSON keeps."""

    task: str
    attempt: int
    round: int
    tip: str
    floor: str
    floor_why: str
    careful: tuple[str, ...] = ()
    small: bool
    tasks: int | None = None
    lines: int
    in_parts: bool
    resolution: Resolution | None = None
    range_diff: str | None = None
    later_run: Moment | None = None
    reads: tuple[Reviewed, ...] = ()
    inputs: Inputs
    record: str
    feature: feature_brief.FeatureRead | None = None
    early: early_taken.Early | None


def there(path: Path) -> str | None:
    """The path, when a file is there."""
    return str(path) if path.is_file() else None


def listed(found: review_facts.Gathered) -> tuple[str, bytes] | None:
    """The file of the backlog's lists, its name in the task's folder and its bytes, or None
    when both lists are empty."""
    if not (found.backlog or found.elsewhere):
        return None
    lists = Lists(backlog=found.backlog, elsewhere=found.elsewhere)
    return named_by_digest(LISTS, lists)


def removed_of(found: review_facts.Gathered) -> tuple[str, bytes] | None:
    """The file of each line the change removes, by file, its name in the task's folder and
    its bytes, or None when it removes none."""
    if not found.removed:
        return None
    return named_by_digest(REMOVED, found.removed)


def named_by_digest(
    pattern: str, given: Lists | tuple[Removed, ...]
) -> tuple[str, bytes]:
    """`given` as a file beside the brief: its name by `pattern` and its digest, so that the
    same content in a later attempt is the same file, and its bytes."""
    encoded = msgspec.json.format(msgspec.json.encode(given))
    return pattern.format(files.digest(encoded)[:SHORT]), encoded


def path_in(folder: Path, named: tuple[str, bytes] | None) -> str | None:
    """The path in the task's folder `folder` of a file beside the brief, or None for none."""
    return str(folder / named[0]) if named else None


def beside(folder: Path, found: review_facts.Gathered) -> None:
    """Write every file beside a brief in the task's folder `folder`, at the paths its inputs
    name: the backlog's lists and the lines the change removes, each one that holds anything."""
    for one in (listed(found), removed_of(found)):
        if one:
            files.publish(folder / one[0], one[1])


def inputs(
    context: Context, found: review_facts.Gathered, topics: tuple[str, ...]
) -> Inputs:
    """The reviewer's inputs, each file of the task's folder that is there; the plan, or the
    fast track's criterion file; the paths of the backlog's lists and of the lines the change
    removes, which `beside` writes; and each repair's list of the range."""
    folder, task = context.folder, context.record.task
    approvals = task.criteria.approvals
    commits = propose_seen.span(context)
    span = "..".join(commits)
    return Inputs(
        ask=task.ask,
        request=there(folder / "task.md"),
        plan=task.plan.path if task.plan else there(folder / "criteria.md"),
        range=span,
        rules=review_facts.rules_of(context.worktree, span),
        worktree=str(context.worktree),
        topics=topics,
        filed=found.filed,
        seen=found.seen,
        lists=path_in(folder, listed(found)),
        gone=found.gone,
        removed=path_in(folder, removed_of(found)),
        repairs=propose_seen.repairs(context, commits),
        load=approvals[-1].load if approvals else None,
        proof=found.proof.tests,
        overlaid=found.proof.overlaid,
    )


def made(
    context: Context,
    found: review_facts.Gathered,
    facts: review_due.Facts,
    topics: tuple[str, ...],
) -> Brief:
    """The brief of the review that is due now."""
    landing, task = context.record.landing or Landing(), context.record.task
    resolution = review_due.resolution_due(landing, context.world)
    later = review.short(context.record, context.world)
    least = review.floor_of(context.record, context.world, facts)
    return Brief(
        task=task.slug,
        attempt=len(landing.reviews) + 1,
        round=round_of(landing, resolution, later),
        tip=context.world.tip or "",
        floor=least.kind,
        floor_why=least.why,
        careful=facts.careful,
        small=bool(task.shape and task.shape.track == "small"),
        tasks=task.plan.tasks if task.plan else None,
        lines=found.lines,
        in_parts=found.lines > READ_AT,
        resolution=resolution,
        range_diff=range_of(context, resolution),
        later_run=later.at if later else None,
        reads=landing.reviews,
        inputs=inputs(context, found, topics),
        record=RECORD.format(len(landing.reviews) + 1),
        feature=review_feature.read_of(context),
        early=review_early.taken(
            context, of_change=resolution is None and later is None, floor=least.kind
        ),
    )


def round_of(landing: Landing, resolution: Resolution | None, later: Red | None) -> int:
    """The round the review that is due counts in: a new one, unless it is a read kept apart
    from the rounds (a conflict's resolution, or the short read of a later run's output)."""
    new_round = resolution is None and later is None
    return max(len(review_due.rounds(landing)) + new_round, 1)


def range_of(context: Context, resolution: Resolution | None) -> str | None:
    """The command that shows what a builder's resolution changed: the task's commits before
    the rebase beside the same commits after it (prompt step 1, `land.due_of` on `main`)."""
    if resolution is None:
        return None
    git = context.ports.git
    old = git.merge_base(context.worktree, resolution.before, resolution.after)
    commits = (
        old or resolution.base,
        resolution.before,
        resolution.base,
        resolution.after,
    )
    return RANGE_DIFF.format(*(one[:SHORT] for one in commits))


def published(context: Context, brief: Brief, found: review_facts.Gathered) -> str:
    """Publish the brief in the task's folder, once for its attempt, with the files of `found`
    beside it at the paths its inputs name (`beside`), and give the brief's path."""
    beside(context.folder, found)
    encoded = msgspec.json.format(msgspec.json.encode(brief))
    short = files.digest(encoded)[:SHORT]
    named = f"reviews/read-{brief.attempt}-{short}.json"
    files.publish(context.folder / named, encoded)
    return named
