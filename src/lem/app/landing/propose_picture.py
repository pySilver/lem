"""The picture of the pull request's explainer page, as one comment of its conversation
(criterion 4 of `docs/plans/2026-12-07-explainer-at-each-approval.md`, task 4; task 3 of
`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`).

`propose` refuses a tip with no page or no picture of the landing's round (`picture_ready`),
before anything is written or pushed: the row `explainer` holds the step before it, and this
refusal holds the proposal whatever ran between them. After the pull request's update and before
the proposal's record, the picture goes as one comment whose text opens with a marker,
`<!-- lem-explainer TIP ROUND -->` (`picture_posted`). Lem finds its comments by that marker and
by their author, the account the forge runs as, never by a stored id: one with this tip's and
round's marker is the picture already made, and nothing is posted or edited again; each other
comment with a marker is an older proposal's picture, deleted by its id, never by
`--delete-last`, which takes the last comment of the account. A comment of another account that
holds the marker is not Lem's: it stays, and it stops no post. A run cut off after the post, or
after the edit, finds the comment by its marker, and posts no second one. A failed post or edit
fails the step before its record, so the merge review is never due over a proposal with no
picture. A pull request that Lem 0.4.26 opened has no picture until its next proposal, which
posts one.

The page of a tip that stands through a clean rebase is a copy of the page of the tip proposed
before (`records/landing/explainer.Page.copied_from`), with the same picture. Its comment is not
posted again: the comment with the marker of the proposal on record (`Landing.proposed.tip` and
the round of that tip's page record; after A, B and C, the one of B, never of A) is edited in
place, so the pull request keeps its one picture comment, no picture is uploaded, and no new
comment notifies a reader. The edit gives it the marker of the new tip and round and a text that
says the picture was made for the tip a builder first made the page for (`Page.first`) and holds
for the new tip, and keeps the part of the old text below Lem's two lines, which holds the picture
gh uploaded. When no comment of Lem's holds either marker (a hand deleted it), the same picture is
posted as a new comment with that text.
"""

import re
from pathlib import Path
from typing import TYPE_CHECKING

from lem.app.landing import explainer_files, explainer_picture, pr_explainers
from lem.kernel.errors import Refusal
from lem.model.landing import explainer
from lem.records.base import Frozen
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing.frame import Context
    from lem.ports.forge_comment import Comment

CODE = "no-explainer"
MARK = "<!-- lem-explainer {tip} {round} -->"
MARKED = re.compile(r"\A<!-- lem-explainer \S+ \d+ -->")
ALT = "The explainer page of this pull request"
# The lines of Lem's own text that open a picture comment (`body_of`); gh's picture follows them.
OWN_LINES = 2


class Picture(Frozen, frozen=True, kw_only=True):
    """The picture of the page of the proposal: its file, the tip and the round it is of, and
    the page's path from the repository's root; for the copy of a page that stands, the tip a
    builder first made the page for (`first`) and the marker of the comment of the proposal on
    record, which the post edits (`held`, None when that proposal's page has no round)."""

    path: Path
    tip: str
    round: int
    page: str
    first: str | None = None
    held: str | None = None

    def marker(self) -> str:
        """The marker that opens the text of its comment."""
        return MARK.format(tip=self.tip, round=self.round)


def picture_ready(context: Context) -> Picture:
    """The picture of the page of the tip in the landing's round; refused when the page or the
    picture is not there."""
    # The proposal is due only after a checked worktree supplies its tip.
    tip = context.world.tip or ""
    slug = context.record.task.slug
    landing_round = (context.record.landing or Landing()).round
    why = explainer_picture.unready(
        context.folder, tip, landing_round, context.world.now
    )
    if why is not None:
        raise refusal(slug, why)
    first = first_of(context, tip)
    return Picture(
        path=explainer_picture.picture_path(context.folder, tip),
        tip=tip,
        round=landing_round,
        page=pr_explainers.path_of(slug, f"{tip}/{explainer.PAGE}"),
        first=first,
        held=held_marker(context) if first else None,
    )


def first_of(context: Context, tip: str) -> str | None:
    """The tip a builder first made the page of `tip` for, when that page is the copy of a
    page that stands (`Page.copied_from`); else None."""
    made = explainer_files.page_of(context.folder, tip, context.world.now)
    return made.first() if made and made.copied_from else None


def held_marker(context: Context) -> str | None:
    """The marker of the picture comment of the proposal on record: its tip and the round of
    that tip's page record; None with no proposal, or a page record with no round."""
    proposed = (context.record.landing or Landing()).proposed
    if proposed is None:
        return None
    page = explainer_files.page_of(context.folder, proposed.tip, context.world.now)
    if page is None or page.round is None:
        return None
    return MARK.format(tip=proposed.tip, round=page.round)


def refusal(slug: str, why: str) -> Refusal:
    """The refusal of the proposal of the task `slug` with no page or no picture, and why."""
    return Refusal(
        CODE,
        f"{why}: no pull request goes without its explainer page and its picture",
        f"lem land next {slug} names the builder of the page; when the builder said that "
        "the skill plannotator-visual-explainer or a browser is missing, lem doctor "
        "names its install line",
    )


def body_of(picture: Picture) -> str:
    """Lem's text of the comment that holds the picture, in `OWN_LINES` lines, which gh ends
    with the picture: for the copy of a page that stands, it says the picture was made for the
    tip a builder first made the page for and holds for the tip now."""
    held = (
        f" The picture was made for {picture.first} and holds for {picture.tip}."
        if picture.first
        else ""
    )
    return (
        f"{picture.marker()}\n"
        f"The explainer page of {picture.tip}, round {picture.round}: `{picture.page}` in the "
        f"checkout of the task's workspace.{held}"
    )


def edited_body(picture: Picture, before: str) -> str:
    """The text of the comment `before` edited for `picture`: Lem's text, then the part of the
    old text below Lem's own lines, which holds the picture gh uploaded, as it was."""
    rest = "".join(before.splitlines(keepends=True)[OWN_LINES:])
    own = body_of(picture)
    return f"{own}\n{rest}" if rest else own


def picture_posted(context: Context, number: int, picture: Picture) -> None:
    """Make the picture of `picture` the one picture comment of the pull request `number`,
    among the comments of the account the forge runs as that hold a marker: keep the one of its
    marker; else, for the copy of a page that stands, edit the one of the proposal on record;
    else post it. Then delete each other one, never the one kept or edited."""
    forge = context.ports.forge
    ours = ours_of(context, number)
    marker = picture.marker()
    kept = {found.id for found in ours if found.body.startswith(marker)}
    if not kept:
        kept = held(context, ours, picture)
    if not kept:
        forge.comment(number, body_of(picture), picture.path, ALT)
    for found in ours:
        if found.id not in kept:
            forge.delete_comment(found.id)


def ours_of(context: Context, number: int) -> tuple[Comment, ...]:
    """The comments of the pull request `number` that the account the forge runs as wrote and
    that open with a marker."""
    forge = context.ports.forge
    login = forge.signed_in()
    return tuple(
        found
        for found in forge.comments(number)
        if found.author == login and lems(found)
    )


def held(context: Context, ours: tuple[Comment, ...], picture: Picture) -> set[int]:
    """Edit, for the copy of a page that stands, the first comment of `ours` with the marker
    of the proposal on record into the comment of `picture`, and give its id; none when the
    page is no copy or no comment holds that marker."""
    marker = picture.held
    if marker is None:
        return set()
    taken = next(
        (found for found in ours if found.body.startswith(marker)),
        None,
    )
    if taken is None:
        return set()
    context.ports.forge.edit_comment(taken.id, edited_body(picture, taken.body))
    return {taken.id}


def lems(found: Comment) -> bool:
    """Whether the text of the comment `found` opens with the marker of a picture comment;
    whose account wrote it, `picture_posted` reads."""
    return MARKED.match(found.body) is not None
