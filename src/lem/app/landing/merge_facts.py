"""The facts of a task as the merge agent's brief gives them, with what its sandbox may not
reach (`skills/lem/prompts/merge.md`): the owner's request, his load and the findings he
accepted, the diff and what moved on the base, the reviews and the decisions with their
stories. The topics come from the main checkout, and the reasons are read again
(`green_shown.now`), so that a reason that no longer counts does not decide the merge, and say
how many experts answered.

`reviews` holds the code reviews; only `gap_round` tells the agent of a gap in the merge reads.
With a round on record, a further gap is the owner's call. `scope_end` names the newest review
round that its fix builder ended as out of scope, whose reason the agent's call names.
"""

import shlex
from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    merge_artifacts,
    merge_compared,
    merge_time,
    merge_world,
    pr_explainers,
    review_files,
    stand_ins,
)
from lem.kernel import paths
from lem.model.decisions import book
from lem.model.landing import (
    green_shown,
    jev_bar,
    merge,
    merge_approval_given,
    merge_approval_keys,
    scope_end,
    stop_list,
    stop_merged,
)
from lem.model.landing.explainer import FOLDER
from lem.records.base import Frozen, Sha
from lem.records.landing.propose import GapRound
from lem.records.landing.record import Landing, Pull, ScopeEnd
from lem.settings.load import team_of

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.records.landing.propose import Proposed
    from lem.records.landing.review import Finding, Reviewed
    from lem.records.record import Record

# The task's files the agent reads where they are, each by the key the standing text names.
TASK_FILES = (
    ("request", "task.md"),
    ("criteria", "criteria.md"),
    ("report", "report.md"),
    ("notes", "notes.md"),
    ("investigation", "investigation.md"),
    ("directions", "directions.md"),
)


class Moved(Frozen, frozen=True, kw_only=True):
    """What moved on the base since the checks, as the merge agent's brief gives it: the base
    the checks ran on, the base now, each commit between them by its sha and subject, the
    files they changed, and which of those the task's change touches too
    (`main:land.moved_of`)."""

    checks_ran_on: Sha
    base_now: Sha
    commits: tuple[tuple[Sha, str], ...]
    files: tuple[str, ...]
    overlap: tuple[str, ...]


class Accepted(Frozen, frozen=True, kw_only=True):
    """A must-fix of the round the owner's stop answer names, which he accepted as a backlog
    item: its id, place and title as the review gave them, or as Lem made them for a file's
    lowered bars (`stop_merged.bar_finding`), and the item's path from the
    repository's root (None when no item of it is on record)."""

    finding: str
    where: str
    title: str
    path: str | None


class StopMerge(Frozen, frozen=True, kw_only=True):
    """The owner's answer "merge with the findings filed" to the review's stop, whose approval
    of the merge is on record: the round it names, the words of each reason the stop's question
    listed, which he approved, and each must-fix of that round he accepted as an item."""

    round: int
    listed: tuple[str, ...]
    must_fix: tuple[Accepted, ...]


class Facts(msgspec.Struct, frozen=True, kw_only=True):
    """The facts of the task as the brief gives them, by the keys of the standing text.
    `jev_raised` explains each item of `filed` that Jev raised (`merge_artifacts.raised_of`),
    and is left out of the brief when there is none."""

    task: str
    ask: str
    worktree: str
    task_directory: str
    pull_request: Pull
    tip: Sha
    range: str
    diff: str
    changed: tuple[str, ...]
    track: str
    files: dict[str, str]
    reviews: tuple[str, ...]
    review_texts: tuple[str, ...]
    decisions: str
    decisions_listed: tuple[book.Listed, ...]
    explainers: tuple[str, ...]
    topics: tuple[str, ...]
    bar_file: str
    green: bool
    not_green: tuple[str, ...]
    careful: bool
    land: str
    owner_merges: str | None
    relands: int
    gap_round: GapRound | None
    time: merge_time.Time
    pictures: tuple[str, ...]
    filed: tuple[str, ...]
    jev_raised: tuple[merge_artifacts.Raised, ...] | msgspec.UnsetType = msgspec.UNSET
    stand_ins: tuple[str, ...]
    try_it: dict[str, str] = msgspec.field(name="try")
    base: Sha
    moved: Moved | None
    load: str | None = None
    stop_answer: StopMerge | None = None
    scope_end: ScopeEnd | None = None


def texts_of(folder: Path, proposed: Proposed) -> dict[str, str]:
    """The task's files the agent reads, by their keys: the pull request's text, the
    proposal's details beside it (the whole text, with the request, the criteria, the checks,
    the notes and each decision's story; none for a proposal of the release before, whose text
    is the whole text), the request, the criteria, the report, the notes, an investigation, and
    the directions, whose line names the approved mockup (`model.task.mockups.approved`)."""
    texts: dict[str, str] = {}
    for key, name in TASK_FILES:
        if (folder / name).is_file():
            texts[key] = str(folder / name)
    if proposed.text:
        texts["pull_request_text"] = str(folder / proposed.text)
    if proposed.details:
        texts["pull_request_details"] = str(folder / proposed.details)
    return texts


def review_texts_of(folder: Path, landing: Landing) -> tuple[str, ...]:
    """The absolute path of each review's own file, `reviews/review-N.md` of the task's folder
    `folder`, beside the answer whose bytes Lem accepted (`review_files.matching_report`), for
    each review of `landing` that has one."""
    found = (
        review_files.matching_report(
            folder, (folder / "reviews",), one.attempt, one.review
        )
        for one in landing.reviews
        if one.review
    )
    return tuple(str(folder / one) for one in found if one is not None)


def explainers_of(folder: Path, tip: Sha) -> tuple[str, ...]:
    """The absolute path of each explainer page of the task's folder `folder` that the pull
    request's text of `tip` names (`pr_explainers.names`); the Markdown version of each is
    inside the page (`model/task/explainer_fold.py`)."""
    return tuple(
        str(folder / FOLDER / name) for name in pr_explainers.names(folder, tip)
    )


def bar_of(checkout: Path) -> Path:
    """The bar file, whose rule 6 the project's builders read: the project's own
    `.claude/agents/lem-builder.md` in the main checkout `checkout` when it is there, else
    Lem's `agents/lem-builder.md` (the two places of `adapters/judge_jev.py`), here under Lem's
    root by the name an update leaves in place (`paths.lasting`), which a brief kept for a
    repeated start still reads."""
    own = checkout / jev_bar.OWN
    if own.is_file():
        return own
    return paths.lasting(paths.root()) / jev_bar.LEMS


def facts_of(context: Context, landing: Landing, read: tuple[Pull, Proposed]) -> Facts:
    """The facts of the proposed tip (`read`: its pull request and proposal) on origin's base
    now; `range` starts at the base the checks ran on."""
    proposed = read[1]
    ran = landing.checked.base if landing.checked else context.world.base
    worktree, task = str(context.worktree), context.record.task
    filed = merge_artifacts.items_of(context, proposed)
    return Facts(
        task=task.slug,
        ask=task.ask,
        worktree=worktree,
        task_directory=str(context.folder),
        pull_request=read[0],
        tip=proposed.tip,
        range=f"{ran}..{proposed.tip}",
        diff=f"git -C {shlex.quote(worktree)} diff {ran}..{proposed.tip}",
        changed=context.ports.git.diff_stat(
            context.workspace.checkout, ran, proposed.tip
        ).paths,
        track="standard" if task.shape and task.shape.track == "full" else "fast",
        files=texts_of(context.folder, proposed),
        reviews=tuple(
            str(context.folder / one.review) for one in landing.reviews if one.review
        ),
        review_texts=review_texts_of(context.folder, landing),
        decisions=f"lem decisions list {task.slug}",
        decisions_listed=book.listed(task),
        explainers=explainers_of(context.folder, proposed.tip),
        topics=tuple(team_of(context.workspace.checkout).flow.topics),
        bar_file=str(bar_of(context.workspace.checkout)),
        green=not green_shown.now(context.record, context.world),
        not_green=green_shown.now(context.record, context.world),
        careful=proposed.careful,
        land=context.world.rules.land,
        owner_merges=merge.authority(context.record, context.world, verdict=False),
        relands=landing.relands,
        gap_round=landing.gap_round,
        time=merge_compared.compared(context.record, context.workspace.state),
        pictures=merge_artifacts.pictures_of(context.folder),
        filed=filed,
        jev_raised=merge_artifacts.raised_of(context, landing, proposed.tip, filed)
        or msgspec.UNSET,
        stand_ins=stand_ins.finals(task.every_stand_in),
        try_it={"worktree": worktree, "checkout": f"gh pr checkout {read[0].number}"},
        base=context.world.base,
        moved=moved_of(context, proposed.tip),
        load=merge_artifacts.load_of(task),
        stop_answer=stop_answer_of(context.record),
        scope_end=scope_end.newest(landing),
    )


def stop_answer_of(record: Record) -> StopMerge | None:
    """His answer "merge with the findings filed" to the review's stop, when the approval on
    record is the one it granted (`merge_approval_given.given`, whether or not it stands now:
    the merge agent's own read decides that), the answer still holds, and he did not say after
    it that he reviews this one (`merge_approval_keys.heard`); else None."""
    landing = record.landing or Landing()
    approval = merge_approval_given.given(landing)
    answer = stop_merged.merged(landing)
    review = stop_merged.answered(landing)
    if approval is None or approval.by_act != merge_approval_keys.STOP_ANSWER:
        return None
    if answer is None or review is None or merge_approval_keys.heard(record):
        return None
    return StopMerge(
        round=answer.round,
        listed=listed_of(record, answer.round),
        must_fix=accepted_of(landing, review),
    )


def listed_of(record: Record, number: int) -> tuple[str, ...]:
    """The words of each reason on the stop's list of round `number`, as a person reads
    them (`green_shown.shown`); none for a round with no list, whose answer approved the
    must-fix only."""
    found = stop_list.of_round(record.landing or Landing(), number)
    reasons = found.reasons if found else ()
    return green_shown.shown(record, tuple(one.text for one in reasons if one.text))


def accepted_of(landing: Landing, review: Reviewed) -> tuple[Accepted, ...]:
    """Each must-fix of `review`, the round his answer names, that the answer filed
    (`stop_merged.to_file`: its `must` and the must-fix of each file whose lowered bars it does
    not hold), with the path of the backlog item Lem filed it as (`stop_merged.filed` reads the
    same places)."""
    paths = {
        one.finding: one.path
        for one in landing.filed
        if one.disposition == "item" and one.path
    }
    return tuple(accepted(one, paths) for one in stop_merged.to_file(review))


def accepted(finding: Finding, paths: dict[str, str]) -> Accepted:
    """The must-fix `finding` he accepted, with the path of its item in `paths`, by the
    finding's id."""
    return Accepted(
        finding=finding.id,
        where=finding.where,
        title=finding.title,
        path=paths.get(finding.id),
    )


def what_moved(context: Context, ran: Sha, tip: Sha) -> Moved:
    """What moved on origin's base since the checks ran on `ran`, beside the files of the
    change up to `tip`."""
    git, checkout, now = (
        context.ports.git,
        context.workspace.checkout,
        context.world.base,
    )
    files = git.diff_stat(checkout, ran, now).paths
    own = set(git.diff_stat(checkout, ran, tip).paths)
    return Moved(
        checks_ran_on=ran,
        base_now=now,
        commits=tuple(
            (made.sha, made.subject) for made in git.commits(checkout, ran, now)
        ),
        files=files,
        overlap=tuple(path for path in files if path in own),
    )


def moved_of(context: Context, tip: Sha) -> Moved | None:
    """What moved on origin's base since the checks ran, beside the files of the change; None
    when origin's base has the checks' base tree (nothing moved, or a revert)."""
    landing = context.record.landing
    checked = landing.checked if landing else None
    if checked is None or merge_world.checks_tree(context) == context.world.base_tree:
        return None
    return what_moved(context, checked.base, tip)
