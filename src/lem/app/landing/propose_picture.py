"""The picture of the pull request's explainer page, as one comment of its conversation
(criterion 4 of `docs/plans/2026-12-07-explainer-at-each-approval.md`, task 4).

`propose` refuses a tip with no page or no picture of the landing's round (`picture_ready`),
before anything is written or pushed: the row `explainer` holds the step before it, and this
refusal holds the proposal whatever ran between them. After the pull request's update and before
the proposal's record, the picture goes as one comment whose text opens with a marker,
`<!-- lem-explainer TIP ROUND -->` (`picture_posted`). Lem finds its comments by that marker,
never by a stored id: one with this tip's and round's marker is the picture already made, and
nothing is posted again; each with another marker is an older proposal's picture, deleted by its
id, never by `--delete-last`, which takes the last comment of the account. A run cut off after the
post finds the comment by its marker, and posts no second one. A failed post fails the step
before its record, so the merge review is never due over a proposal with no picture. A pull
request that Lem 0.4.26 opened has no picture until its next proposal, which posts one.
"""

import re
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.landing import explainer_files, explainer_picture, pr_explainers
from lem.kernel.errors import Refusal
from lem.model.landing import explainer, explainer_row
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.ports.forge_comment import Comment

CODE = "no-explainer"
MARK = "<!-- lem-explainer {tip} {round} -->"
MARKED = re.compile(r"\A<!-- lem-explainer \S+ \d+ -->")
ALT = "The explainer page of this pull request"


class Picture(Frozen, frozen=True, kw_only=True):
    """The picture of the page of the proposal: its file, the tip and the round it is of, and
    the page's path from the repository's root."""

    path: Path
    tip: str
    round: int
    page: str

    def marker(self) -> str:
        """The marker that opens the text of its comment."""
        return MARK.format(tip=self.tip, round=self.round)


def picture_ready(context: Context) -> Picture:
    """The picture of the page of the tip in the landing's round; refused when the page or the
    picture is not there."""
    # The proposal is due only after a checked worktree supplies its tip.
    tip = context.world.tip or ""  # pragma: no mutate
    slug = context.record.task.slug
    path = explainer_picture.picture_path(context.folder, tip)
    why = unready(context, tip, path)
    if why is not None:
        raise refusal(slug, why)
    page = pr_explainers.path_of(slug, f"{tip}/{explainer.PAGE}")
    return Picture(
        path=path, tip=tip, round=(context.record.landing or Landing()).round, page=page
    )


def unready(context: Context, tip: str, path: Path) -> str | None:
    """Why the proposal of `tip` has no page or no picture at `path` of the landing's round."""
    page = explainer_files.page_of(context.folder, tip, context.world.now)
    landing_round = (context.record.landing or Landing()).round
    reads = explainer_picture.picture_reads(path)
    return explainer_row.unready(page, tip, landing_round, picture=reads)


def refusal(slug: str, why: str) -> Refusal:
    """The refusal of the proposal of the task `slug` with no page or no picture, and why."""
    return Refusal(
        CODE,
        f"{why}: no pull request goes without its explainer page and its picture",
        f"lem land next {slug} names the builder of the page; when the builder said that "
        "the skill plannotator-visual-explainer or Google Chrome is missing, lem doctor "
        "names its install line",
    )


def body_of(picture: Picture) -> str:
    """The text of the comment that holds the picture, which gh ends with the picture."""
    return (
        f"{picture.marker()}\n"
        f"The explainer page of {picture.tip}, round {picture.round}: `{picture.page}` in the "
        "checkout of the task's workspace."
    )


def picture_posted(context: Context, number: int, picture: Picture) -> None:
    """Make the picture of `picture` the one picture comment of the pull request `number`:
    post it unless its marker is there, then delete each comment of another marker."""
    forge = context.ports.forge
    marker = picture.marker()
    ours = tuple(filter(lems, forge.comments(number)))
    if not any(found.body.startswith(marker) for found in ours):
        forge.comment(number, body_of(picture), picture.path, ALT)
    for found in ours:
        if not found.body.startswith(marker):
            forge.delete_comment(found.id)


def lems(found: Comment) -> bool:
    """Whether the comment `found` is a picture comment of Lem's, by its marker."""
    return MARKED.match(found.body) is not None
