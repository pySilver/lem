"""The server's duties as a page and its stream read them."""

from typing import TYPE_CHECKING

from lem.board import release_look
from lem.board.duties.memory import MEMORY
from lem.board.inputs.parts import Note

if TYPE_CHECKING:
    from pathlib import Path

    from lem.board.views.world import World


def revision(state: Path) -> str:
    """The duty results that appear on the current workspace's pages: the problems as its
    status bar shows them (`MEMORY.problems_of`), a failed loop of the server too, the merges
    the server runs and the last word of each, and the newer release of Lem its notice shows
    (`release_look.HELD`), so that each one that comes or goes moves the board's version."""
    checkout = state.parent.parent
    kept = MEMORY.of(checkout)
    shown = (
        MEMORY.problems_of(checkout),
        sorted(kept.running()),
        kept.said.copy(),
        release_look.HELD.mark,
    )
    return repr(shown) if any(shown) else ""


def note_of(checkout: Path, drawn: World) -> Note | None:
    """The server's last word on the open task's merge, or None: None too once the task's
    record shows its cleanup done (`landing.cleaned`), since the server keeps its word until
    it starts again, and a merged task's word ("... which removes its worktree") would else
    stay after the worktree went."""
    slug = drawn.viewer.task or ""
    said = MEMORY.of(checkout).said.get(slug)
    if not said or cleaned(drawn, slug):
        return None
    return Note(look="lem", icon="code-pull-request", said=said)


def cleaned(drawn: World, slug: str) -> bool:
    """Whether the record of the task `slug` in the world shows its cleanup done."""
    return any(
        seen.record.landing is not None and seen.record.landing.cleaned is not None
        for seen in drawn.tasks
        if seen.record.task.slug == slug
    )
