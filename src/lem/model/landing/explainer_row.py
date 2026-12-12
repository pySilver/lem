"""`explainer`: the explainer page of the pull request and its picture, made for the tip it will
propose, after the review and before `propose` (criterion 4 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`, task 4).

It holds while `explainer/TIP/explainer.json` of the world's tip says made in the landing's
round, and the page `explainer.html` and its picture `explainer.png` are beside it
(`World.explained`). A page is of one
proposal, not of one tip: a new round on the same tip (a careful call after the proposal, a read
that asks another round) makes the page due again, so the page and the picture never tell the
verdict of an earlier round. A page of Lem 0.4.26 names no round, so its pull request takes a new
page at its next proposal. A new tip after a clean rebase may take the page of the tip proposed
before with no builder (`page_stands.py`): the step copies it under the new tip with a record that
says made in the landing's round, so the row holds for it as for a builder's page. The row reads
no block: a builder that gave the page up twice, or a
skill that is not installed, holds the task `blocked` (`explainer_block.py`), and the session stops
under it as under any block.
"""

from typing import TYPE_CHECKING

from lem.model.landing.world import Due, Held
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.model.landing.world import World
    from lem.records.landing.explainer import Page
    from lem.records.record import Record

STEP = "explainer"


def explained(page: Page | None, tip: str | None, *, picture: bool) -> int | None:
    """The landing's round in which the page of `tip` was made, when its record `page` says made
    for that tip and the page with its picture is beside it (`picture`); None otherwise, and
    for a page of Lem 0.4.26, which names no round."""
    if page is None or not page.made or not picture:
        return None
    return page.round if page.tip == tip else None


def holds(record: Record, world: World) -> Held | Due:
    """Whether the page and the picture of the world's tip are made in the landing's round."""
    landing_round = (record.landing or Landing()).round
    if world.explained == landing_round:
        return Held(
            why=f"the explainer page and its picture of this tip are made in round {landing_round}"
        )
    return Due(
        step=STEP,
        why=(
            f"the explainer page and its picture of this tip are not made in round "
            f"{landing_round}: a builder makes them before the proposal"
        ),
    )


def unready(
    page: Page | None, tip: str, landing_round: int, *, picture: bool
) -> str | None:
    """Why the proposal of `tip` in the round `landing_round` has no page or no picture, or
    None when it has both."""
    if page is None or page.tip != tip or page.round != landing_round:
        return f"no explainer page of {tip} is made in round {landing_round}"
    if not page.made:
        return f"the explainer page of {tip} was given up: {page.why}"
    if not picture:
        return f"the explainer page of {tip} has no picture that reads"
    return None
