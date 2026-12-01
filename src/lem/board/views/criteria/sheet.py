"""The part of the card of the criteria's wait that is no rule: the criteria as the task's
session wrote them, rendered with the task's pictures."""

from typing import TYPE_CHECKING

from lem.board.views.artifacts.addresses import media_href
from lem.board.views.artifacts.documents import document, forge_of

if TYPE_CHECKING:
    from lem.board.inputs.parts import Document
    from lem.board.views.world import Seen, World


def written(world: World, seen: Seen, text: str | None) -> Document | None:
    """The criteria as the task's session wrote them, or None before it did."""
    if text is None:
        return None
    slug = seen.record.task.slug
    media = media_href(world, slug)
    return document(f"waiting-{slug}", text, forge_of(seen.record), media=media)
