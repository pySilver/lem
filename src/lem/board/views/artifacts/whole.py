"""A document of the Artifacts page shown whole in the place of its parts (criterion 5 of
`docs/plans/2026-12-11-artifacts-tab-rethought.md`): its file name, a link that opens it on the
list of the task's files, and its whole text as the board shows a text file, so that nothing of
it is lost; or, with no text, why the page shows none.

The board reads no text of a file over `folder.CAP` bytes (`folder.text_of`). Such a document is
its name and its link, and the list says where the file is, as for any file over the limit
(`body.py`); no address of the board serves a markdown file's text (decision 11, A). The largest
of the page's three documents in this repository was 8,754 bytes (2026-12-11).
"""

from typing import TYPE_CHECKING

from lem.board.inputs.task.artifacts import Whole
from lem.board.views.artifacts import addresses, lines

if TYPE_CHECKING:
    from lem.board.inputs.parts import Link
    from lem.board.views.world import Seen, World

UNREAD = (
    "The board has no text of this file: open it on the list, which says where it is."
)
OPEN = "Open {0} on the list of the task’s files"


def whole_of(world: World, seen: Seen, name: str) -> Whole:
    """The document `name` of the task whole: its text as a text file, or why it has none."""
    link = link_of(world, seen, name)
    text = seen.text(name)
    if text is None:
        return Whole(name=name, link=link, said=UNREAD)
    return Whole(name=name, link=link, text=lines.ANSI.sub("", text))


def link_of(world: World, seen: Seen, name: str, label: str | None = None) -> Link:
    """The link that opens the file `name` on the list of the task's files."""
    return addresses.file_link(
        world, seen.record.task.slug, name, label or name, OPEN.format(name)
    )
