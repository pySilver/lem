"""`lem land explainer SLUG` while the landing prepares: the page and the picture owed for the
proposal of the world's tip in the landing's round (`model/landing/explainer_row.py`), and the
builder that makes them.

It names the builder with its inputs, none of which needs a pull request (`explainer_inputs.py`):
the tip (the worktree's HEAD) and the base its checks ran on, the round's review or the line that
the review gave no usable answer, the criteria, the report, the notes, the owner's last look with
the `git range-diff` command from it or the line that says why it cannot be shown
(`explainer_since.py`), the file of the lines Lem gives the page, which it writes then (the
verdict, the checks, each criterion with what proves it, each decision with `branch.one_lab` as
the settings give it, and what keeps the request from green, `explainer_given.py`), and the
drafts to write; or why no page is owed (the page and the picture of that tip are made in this
round). With the skill not where Claude Code reads it, no builder can make the page: it names the
`--missing` end, which holds the task blocked at once (`explainer_end.py`).
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.landing import (
    explainer_files,
    explainer_given,
    explainer_inputs,
    explainer_made,
    explainer_picture,
    explainer_said,
    explainer_since,
    explainer_told,
)
from lem.app.landing.frame import bound
from lem.app.tasks import where
from lem.kernel import clock
from lem.model.decisions.experts import OneLab
from lem.model.landing import explainer, last_look
from lem.records.base import Frozen, Moment
from lem.records.record import Record
from lem.store import places

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope


class Seen(Frozen, frozen=True, kw_only=True):
    """What the command reads while the landing prepares: the record, the state's folder, the
    task's folder, the worktree, its tip, whether Claude Code loads the skill, now, the
    owner's last look the page of the tip opens with (None on a first look), and the settings'
    `branch.one_lab`, which the proposal takes."""

    record: Record
    state: Path
    folder: Path
    worktree: Path
    tip: str | None
    skill: bool
    now: Moment
    since: last_look.Since | None = None
    one_lab: OneLab = "agent"


def green_now() -> tuple[str, ...]:
    """No reason that keeps the request from green."""
    return ()


def head_of(workspace: places.Workspace, worktree: Path) -> str | None:
    """The commit at the HEAD of `worktree`, None while the worktree is not there."""
    if not worktree.is_dir():
        return None
    return bound(workspace).git.tip(worktree, "HEAD")


def seen_of(workspace: places.Workspace, record: Record) -> Seen:
    """What the command reads for the task of `record`."""
    slug = record.task.slug
    worktree = where.worktree(workspace, slug)
    folder = places.task_folder(workspace.state, slug)
    tip = head_of(workspace, worktree)
    return Seen(
        record=record,
        state=workspace.state,
        folder=folder,
        worktree=worktree,
        tip=tip,
        skill=explainer_files.skill_found(workspace.checkout),
        now=clock.now(),
        since=explainer_since.of_record(
            explainer_since.Repository(bound(workspace).git, worktree),
            folder,
            tip,
            record,
        ),
        one_lab=explainer_given.one_lab_of(workspace),
    )


def landing_round(seen: Seen) -> int:
    """The landing's round."""
    return explainer_inputs.landing_round(seen.record)


def told(seen: Seen) -> explainer_said.Owed:
    """The page owed for the proposal of the worktree's tip in the landing's round, with the
    builder's inputs, or why none is owed."""
    slug, tip = seen.record.task.slug, seen.tip
    if tip is None:
        return explainer_said.Owed(
            task=slug, why=f"the worktree of {slug} is not there"
        )
    left = explainer_picture.unready(seen.folder, tip, landing_round(seen), seen.now)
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
            since=seen.since,
            lines=None
            if left is None
            else str(explainer_given.path_of(seen.folder, tip)),
        ),
    )


def owed_envelope(seen: Seen, not_green: explainer_given.Open = green_now) -> Envelope:
    """The page owed and its builder, with the file of the lines Lem gives it written, what
    keeps the request from green read by `not_green` then only (`explainer_open.py`); the end
    that blocks when no builder can make it; or why none is owed."""
    said = told(seen)
    if not seen.skill:
        unbuilt = explainer_told.unbuilt(said, explainer.NOT_INSTALLED)
        return explainer_said.owed_envelope(said, unbuilt)
    if said.owed and said.lines is not None:
        explainer_given.written(
            Path(said.lines),
            explainer_given.text_of(seen.record, seen.one_lab, not_green()),
        )
    return explainer_said.owed_envelope(said, explainer_told.round_builder(said))
