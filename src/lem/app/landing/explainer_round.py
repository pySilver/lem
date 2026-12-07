"""`lem land explainer SLUG` while the landing prepares: the page and the picture owed for the
proposal of the world's tip in the landing's round (`model/landing/explainer_row.py`), and the
builder that makes them.

It names the builder with its inputs, none of which needs a pull request (`explainer_inputs.py`):
the tip (the worktree's HEAD) and the base its checks ran on, the round's review or the line that
the review gave no usable answer, the criteria, the report, and the drafts to write; or why no page
is owed (the page and the picture of that tip are made in this round). With the skill not where
Claude Code reads it, no builder can make the page: it names the `--missing` end, which holds the
task blocked at once (`explainer_end.py`).
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.landing import (
    explainer_files,
    explainer_inputs,
    explainer_made,
    explainer_picture,
    explainer_said,
    explainer_told,
)
from lem.app.landing.frame import bound
from lem.app.tasks import where
from lem.kernel import clock
from lem.model.landing import explainer, explainer_row
from lem.records.base import Frozen, Moment
from lem.records.landing.record import Landing
from lem.records.record import Record
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Seen(Frozen, frozen=True, kw_only=True):
    """What the command reads while the landing prepares: the record, the state's folder, the
    task's folder, the worktree, its tip, whether Claude Code loads the skill, and now."""

    record: Record
    state: Path
    folder: Path
    worktree: Path
    tip: str | None
    skill: bool
    now: Moment


def head_of(workspace: places.Workspace, worktree: Path) -> str | None:
    """The commit at the HEAD of `worktree`, None while the worktree is not there."""
    if not worktree.is_dir():
        return None
    return bound(workspace).git.tip(worktree, "HEAD")


def seen_of(workspace: places.Workspace, record: Record) -> Seen:
    """What the command reads for the task of `record`."""
    slug = record.task.slug
    worktree = where.worktree(workspace, slug)
    return Seen(
        record=record,
        state=workspace.state,
        folder=places.task_folder(workspace.state, slug),
        worktree=worktree,
        tip=head_of(workspace, worktree),
        skill=explainer_files.skill_found(workspace.checkout),
        now=clock.now(),
    )


def landing_round(seen: Seen) -> int:
    """The landing's round."""
    return (seen.record.landing or Landing()).round


def unready(seen: Seen, tip: str) -> str | None:
    """Why the page and the picture of `tip` are not made in the landing's round, or None."""
    page = explainer_files.page_of(seen.folder, tip, seen.now)
    path = explainer_picture.picture_path(seen.folder, tip)
    reads = explainer_picture.picture_reads(path)
    return explainer_row.unready(page, tip, landing_round(seen), picture=reads)


def told(seen: Seen) -> explainer_said.Owed:
    """The page owed for the proposal of the worktree's tip in the landing's round, with the
    builder's inputs, or why none is owed."""
    slug, tip = seen.record.task.slug, seen.tip
    if tip is None:
        return explainer_said.Owed(
            task=slug, why=f"the worktree of {slug} is not there"
        )
    left = unready(seen, tip)
    drafts = explainer_made.drafts_of(seen.folder, tip)
    given = explainer_inputs.Given(
        record=seen.record, folder=seen.folder, worktree=seen.worktree
    )
    return explainer_inputs.owed(
        given,
        explainer_said.Owed(
            task=slug,
            tip=tip,
            owed=left is not None,
            why=left or explainer_told.made_line(tip, landing_round(seen)),
            page=str(explainer_files.page_path(seen.folder, tip)),
            draft=str(drafts.page),
            markdown=str(drafts.markdown),
            picture=str(drafts.picture),
        ),
    )


def owed_envelope(seen: Seen) -> Envelope:
    """The page owed and its builder, the end that blocks when no builder can make it, or why
    none is owed."""
    said = told(seen)
    if not seen.skill:
        unbuilt = explainer_told.unbuilt(said, explainer.NOT_INSTALLED)
        return explainer_said.owed_envelope(said, unbuilt)
    return explainer_said.owed_envelope(said, explainer_told.round_builder(said))
