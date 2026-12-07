"""The explainer page of the world's tip, as the row `explainer` reads it
(`model/landing/explainer_row.py`): the landing's round in which its page was made, when the page's
record says made for that tip and its picture reads beside it."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import explainer_files, explainer_picture
from lem.model.landing import explainer_row
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.world import World


def gathered(state: Path, slug: str, world: World) -> World:
    """`world` with the round of the page of its tip made in the folder of the task `slug` in
    the state's folder `state`."""
    tip = world.tip
    if tip is None:
        return world
    folder = places.task_folder(state, slug)
    page = explainer_files.page_of(folder, tip, world.now)
    picture = explainer_picture.picture_reads(
        explainer_picture.picture_path(folder, tip)
    )
    return replace(world, explained=explainer_row.explained(page, tip, picture=picture))
