"""The New task overlay, which the frame draws once on every page that may act, as it draws the
search (`views/frame/page.py`): the form that starts a task from the owner's words and images
over the view on the screen.

The part that holds the box and the images keeps one id of the workspace across a refresh and a
visit (`nt-draft-WORKSPACE`), so that what the owner typed and pasted stays while the board
refreshes and after a refused start. A start that came back refused names `new=open` in its
address: the overlay is drawn open, with the start's note in it.
"""

from typing import TYPE_CHECKING

from lem.board.inputs.forms import TextBox
from lem.board.inputs.new_task import NewTask

if TYPE_CHECKING:
    from lem.board.inputs.parts import Note
    from lem.board.views.world import World

# The most characters the box takes, as `main`'s form took them.
LONGEST = 2000
ROWS = 5
# The formats the start act takes (`board/acts/images.py`), as the file input asks for them.
ACCEPT = "image/png,image/jpeg,image/gif,image/webp"


def new_task(world: World, note: Note | None) -> NewTask | None:
    """The overlay of the world's workspace, open with `note` when the address says so; none
    where the page may not act."""
    viewer = world.viewer
    if not viewer.may_act:
        return None
    workspace = viewer.workspace
    box = TextBox(
        name="words",
        id=f"nt-words-{workspace}",
        label="What should Lem do?",
        placeholder="Add the gift note to the CSV export",
        rows=ROWS,
        longest=LONGEST,
        required=True,
    )
    return NewTask(
        action=f"{viewer.base}/tasks",
        under=viewer.view,
        box=box,
        draft=f"nt-draft-{workspace}",
        images=f"nt-images-{workspace}",
        accept=ACCEPT,
        open=viewer.new_open,
        note=note if viewer.new_open else None,
    )
