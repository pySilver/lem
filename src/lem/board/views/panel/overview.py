"""The tab Overview of a task (`board_task.overview_tab` on `main`): its cards in their order. A
task whose journal became one summary shows that summary and draws no progress, whose
checks, review and decisions went with its events and would read as none. The task's explainer
pages stand first, for a pruned task too, whose folder keeps them: one current page, the others
in a closed fold (`current_explainer.py`); only a merge review that calls the owner and a breaker
that waits for him stand above them, since they wait for him. The images
of its `media/` folder that no pair holds come next, then the summary, the other cards, the
large card and the verdict."""

from typing import TYPE_CHECKING

from lem.board.inputs.task.overview import Overview
from lem.board.views.artifacts import addresses
from lem.board.views.panel import (
    building,
    images,
    merged,
    progress,
    pruned,
    review,
    verdict,
)
from lem.board.views.panel.answered import answered
from lem.board.views.panel.breaker import breaker
from lem.board.views.panel.current_explainer import explainers_card
from lem.board.views.panel.now import now
from lem.board.views.panel.parked import parked

if TYPE_CHECKING:
    from lem.board.views.standing import Standing
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Rows


def overview(
    world: World,
    seen: Seen,
    rows: Rows,
    standing: Standing,
    keep_days: int | None = None,
) -> Overview:
    """The Overview of the task of `seen`, with its rows of what waits for the owner and
    the days a pruned task's folder kept everything (`state.keep_days`, None while the
    settings do not read)."""
    summary = pruned.pruned(world, seen, standing, keep_days)
    card = review.review(world, seen)
    calls = card is not None and card.calls
    shared = {
        "building": building.building(world, seen),
        "verdict": verdict.verdict(world, seen),
        "explainers": explainers_card(world, seen, calls=calls),
        "now": now(world, seen, rows, standing),
        "images": images.images(
            seen.files, addresses.media_href(world, seen.record.task.slug)
        ),
    }
    if summary is not None:
        return Overview(pruned=summary, **shared)
    return Overview(
        answered=answered(world, seen),
        review=card or merged.review(world, seen),
        parked=parked(world, seen),
        breaker=breaker(world, seen, rows),
        phases=progress.progress(world, seen, standing),
        **shared,
    )
