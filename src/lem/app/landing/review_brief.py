"""What `lem land read SLUG` gives the review agent when it needs one: the review that is due, its
floor and why, the facts of the change, the reviews before it, and its inputs, with nothing of
the builder's reasoning. The brief is published as `reviews/read-N-DIGEST.json` in the task's
folder, N being the attempt, and the agent reads it as `prompts/review.md` says; a feature's
brief holds what its review reads beside it, which `prompts/feature-review.md` says
(`review_feature.py`). The base's backlog items and those of other open tasks' branches go
beside it, in `reviews/lists-DIGEST.json`, which the brief names: the agent reads the brief
whole, and it needs these lists only for the `open` of a should or of a defect outside the
change (`prompts/review.md`, step 5); 65 briefs held 2,620,491 characters of them
(four-token-cuts-with-no-trial, `token-report/report.md`, 2026-12-11). Each line the change
removes, by file, goes beside it too, in `reviews/removed-DIGEST.json`, which the brief names:
the 466 removed rows of one change are some thousands of lines (unmeasured estimate), and the
brief stays its size. One function writes every file beside a brief (`beside`), for the
review's brief and for the early read's (`early_brief.py`), so that the path either names is a
file that is there.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    feature_brief,
    propose_seen,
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
# in the plan's own cuts. A guess, not a measurement (`READ_AT` on `main`).
READ_AT = 800
RANGE_DIFF = "git range-diff {0}..{1} {2}..{3}"
# The characters of the digest that names a published brief.
SHORT = 12
# The folder of the project's review tool, where it keeps each profile and lens.
REVIEW_TOOL = ".revmux"
# Where Lem or the review agent writes the record, in the task's folder, by the attempt.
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
    """The facts of the change and its proof for the reviewer. `lists` and `removed` point to
    separate files so the brief need not carry them. Git gives every removed line, a deleted
    file whole and a binary file by path. The reviewer judges which were tests and checks each
    repair place by place.
    """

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
    """The review due for this tip and round, with its floor, reasons and inputs. `later_run`
    names the run a short read reads: after a failed run, or when what a test printed is not
    what the newest review read. Keep `early` in the JSON even when no fast track read counts
    (`review_early.py`).
    """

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
    draft: str | None = None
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
    """The review due now. With proof to judge, or with review limits, `review.briefed`
    adds any valid early read before it publishes the brief."""
    landing, task = context.record.landing or Landing(), context.record.task
    resolution = review_due.resolution_due(landing, context.world)
    later = review.short(context.record, context.world)
    least = review.floor_of(context.record, context.world, facts)
    return Brief(
        task=task.slug,
        draft=landing.draft.url
        if landing.draft and landing.draft.tip == context.world.tip
        else None,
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
        early=None,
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
