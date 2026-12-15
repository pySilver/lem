"""What the polish builder gets (`land.cmd_polish` on `main`; `stages/polish.md` keeps it as
`polish.json` in the task's folder): the task's own commits, which the pass reads, and what comes
after `before` is the pass's own."""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.model.criteria import load_part
from lem.model.landing import polish
from lem.records.base import Frozen
from lem.store import reviewer_items

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.records.landing.start import Polished
    from lem.records.record import Record

SHORT = 9


class Brief(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The task, its track, whether the pass is done, the tip it started at, the range and
    the subjects of the task's own commits, the plan, the report and the defects outside the
    task it names, the backlog's folder, the item the task started from, which the pass
    removes when the branch still holds it, what the pass may not change, and the load the
    owner approved (`load_part.py`), which no fix may break."""

    task: str
    size: str
    done: bool
    before: str
    commits_range: str = msgspec.field(name="range")
    commits: tuple[str, ...]
    plan: str | None
    report: str | None
    outside: str | None
    backlog: str
    started_from: str | None = msgspec.field(name="item")
    frozen: tuple[str, ...]
    load: str | None = None


def present(context: frame.Context, name: str) -> str | None:
    """The path of a file of the task's folder, when it is there."""
    path = context.folder / name
    return str(path) if path.is_file() else None


def subjects(context: frame.Context, since: str, until: str) -> tuple[str, ...]:
    """Each commit of the range, short, with its subject."""
    commits = context.ports.git.commits(context.worktree, since, until)
    return tuple(subject_of(one.sha, one.subject) for one in commits)


def subject_of(sha: str, subject: str) -> str:
    """A commit as `git log --format=%h %s` gives it."""
    short = sha[:SHORT]
    return f"{short} {subject}"


def tracked(named: str | None) -> str | None:
    """The task's item when it is in the backlog folder: a reviewer's item under
    `.lem/state/backlog/` is no file of the branch, and leaves after the merge
    (`merge_item.py`). An item the owner's Keep wrote is in the backlog folder but untracked in
    the main checkout, so the branch does not hold it and the pass removes nothing."""
    if named is None or reviewer_items.in_backlog(Path(named)):
        return None
    return named


def contract(record: Record) -> tuple[str, ...]:
    """What the pass may not change, as its builder reads it: each file of a criterion's test,
    sorted, and the plan. A test Lem named as broken by the base stays in it: the landing's
    repair builder repairs it, not the pass (decision 18 of the task
    base-broken-criteria-tests-get-repaired). The check of `--done` lets that repair through
    (`polish.frozen`)."""
    files = tuple(sorted(polish.contract_of(record)))
    plan = record.task.plan
    if plan is None:
        return files
    return (*files, plan.path)


def brief_of(context: frame.Context, kept: Polished) -> Brief:
    """The brief of the pass that started at `kept.before`."""
    task, before = context.record.task, kept.before
    base = context.ports.git.merge_base(context.worktree, before, context.world.base)
    start = base or context.world.base
    return Brief(
        task=task.slug,
        size="small" if task.shape is None else task.shape.track,
        done=kept.after is not None,
        before=before,
        commits_range=f"{start}..{before}",
        commits=subjects(context, start, before),
        plan=None if task.plan is None else task.plan.path,
        report=present(context, "report.md"),
        outside=present(context, "outside.md"),
        backlog=polish.BACKLOG,
        started_from=tracked(task.backlog_item),
        frozen=contract(context.record),
        load=load_part.approved(task),
    )
