"""What the review step reads from git besides the world: the change's size, its edits of Lem's
own settings files (`app/landing/review_edits.py`), the backlog folder at the base, the items
the branch adds that `file` did not write (`land.due`, `land.careful`, `land.base_items` and
`land.branch_items` on `main`), the items each other open task's branch adds, each with its
task, which a review names as a defect's `open` item by `SLUG:PATH`, so that no second item is
filed for a defect another task filed, with Jev asked or not
(`app/landing/backlog_elsewhere.py`), each path the change deleted or moved, a move with where
it went, with no pattern of paths, so that the reviewer sees a test that left what runs, each
line the change removes, by file, from git alone, which the review's inputs name as a file of its
own (`review_brief.py`, `removed`), so that the first round judges each test the change removes
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, rule D), the proof of the criteria on
record (`app/landing/review_proof.py`), and each line under `## Seen, not filed` of the task's
report that carries `under:`, a defect a builder or the polish pass saw and gave no item
(`app/landing/jev_items.py`), so that the review files no second finding for it unless its own
call is over the bar."""

import shlex
from typing import TYPE_CHECKING

import msgspec

from lem.app.landing import (
    backlog,
    backlog_elsewhere,
    jev_items,
    propose_seen,
    review_edits,
    review_proof,
)
from lem.model.landing import careful, review_due
from lem.ports.git_changes import Gone, Removed
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    from lem.app.landing.frame import Context
    from lem.model.landing.items import BacklogItem


class Seen(Frozen, frozen=True, kw_only=True):
    """An item of the backlog as a reviewer is told of it: its path, `where` and title; and
    for an item another open task's branch adds, that task, the `open` that names it and its
    whole text, so that the reviewer reads no other task's branch or worktree."""

    path: str
    where: str | None = None
    title: str
    task: str | None = None
    open: str | None = None
    text: str | None = None

    @classmethod
    def elsewhere(cls, one: backlog_elsewhere.Elsewhere) -> Seen:
        """An item another open task's branch adds, with its task, the `open` that names it,
        `SLUG:PATH`, and its whole text."""
        found = one.entry
        return cls(
            path=found.path,
            where=found.where,
            title=found.title,
            task=one.task,
            open=one.key,
            text=one.text,
        )


type Told = tuple[Seen, ...]


class Gathered(Frozen, frozen=True, kw_only=True):
    """The change's facts: its lines, the edits of the settings files, the base's backlog
    files and items, the items the branch adds that no review's filing wrote, the lines of the
    report's `## Seen, not filed` that carry `under:`, the items other open tasks' branches
    add, each path the change deleted or moved, each line it removes by file, and each test of
    the proof on record with the files of its overlay the branch changed."""

    lines: int
    edits: careful.Edits
    at_base: frozenset[str]
    backlog: Told = ()
    filed: Told = ()
    seen: tuple[str, ...] = ()
    gone: tuple[Gone, ...] = ()
    removed: tuple[Removed, ...] = ()
    elsewhere: Told = ()
    proof: review_proof.Proof = review_proof.Proof()


def told(found: Iterable[BacklogItem]) -> Told:
    """Items as a reviewer is told of them."""
    return msgspec.convert(tuple(found), Told, from_attributes=True)


def filed_by_others(context: Context, there: frozenset[str]) -> Told:
    """The items the branch adds that no review's filing wrote: the builder's and the
    polish pass's."""
    written = {filed.path for filed in (context.record.landing or Landing()).filed}
    tip = context.world.tip or ""
    found = backlog.added(context.ports.git, context.worktree, tip, there)
    return told(one for one in found if one.path not in written)


def gathered(context: Context) -> Gathered:
    """The facts of the change from the base the branch is on (git's merge base of origin's
    base and the tip, which a passed run on a base that moved since keeps) to the worktree's
    tip: one diff, one list of what it deleted or moved, one list of the lines it removes, and
    one look at that base's backlog files; and the proof on record, with one diff of its
    own base and tip."""
    git, worktree = context.ports.git, context.worktree
    span = propose_seen.span(context)
    stat = git.diff_stat(worktree, *span)
    there = backlog.files_at_base(git, worktree, span[0], stat.paths)
    return Gathered(
        lines=stat.added + stat.removed,
        edits=review_edits.edits(git, worktree, span, stat.paths),
        at_base=there,
        backlog=told(backlog.at_base(git, worktree, span[0], there)),
        filed=filed_by_others(context, there),
        seen=jev_items.seen_lines(context),
        gone=git.gone(worktree, *span),
        removed=git.removed(worktree, *span),
        elsewhere=tuple(
            map(
                Seen.elsewhere,
                backlog_elsewhere.others(
                    git, context.workspace, context.record.task.slug
                ),
            )
        ),
        proof=review_proof.proven(context),
    )


def facts(context: Context, found: Gathered) -> review_due.Facts:
    """What `read --record` checks a review against."""
    return review_due.Facts(
        careful=careful.reasons(context.record, found.edits, context.world.feature),
        folder=backlog.FOLDER,
        at_base=found.at_base,
        elsewhere=frozenset(filter(None, (one.open for one in found.elsewhere))),
    )


def rules_of(worktree: Path, span: str) -> str:
    """The command that gives the rules of the change's range, its path quoted for the
    shell."""
    return shlex.join(("lem", "--repo", str(worktree), "rules", "--range", span))
