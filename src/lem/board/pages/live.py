"""The server's duties as a page and its stream read them."""

from typing import TYPE_CHECKING

from lem.board.duties.memory import MEMORY
from lem.board.inputs.parts import Note

if TYPE_CHECKING:
    from pathlib import Path


def revision(state: Path) -> str:
    """The duty results that appear on the current workspace's pages: the problems as its
    status bar shows them (`MEMORY.problems_of`), a failed loop of the server too, the merges
    the server runs and the last word of each, so that each one that comes or goes moves the
    board's version."""
    checkout = state.parent.parent
    kept = MEMORY.of(checkout)
    shown = (
        MEMORY.problems_of(checkout),
        sorted(kept.running()),
        kept.said.copy(),
    )
    return repr(shown) if any(shown) else ""


def note_of(checkout: Path, slug: str | None) -> Note | None:
    """The server's last word on the open task's merge, or None."""
    said = MEMORY.of(checkout).said.get(slug or "")
    return Note(look="lem", icon="code-pull-request", said=said) if said else None
