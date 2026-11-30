"""The New task overlay, which the frame draws once on every page that may act
(`board/views/frame/new_task.py`, `templates/new-task.html`)."""

from lem.board.inputs.forms import TextBox
from lem.board.inputs.parts import Input, Note
from lem.board.inputs.text import Href, Plain


class NewTask(Input, frozen=True, kw_only=True):
    """The overlay: where its form posts, the view it was opened over (`in`), the box of the
    owner's words, the id of the part that keeps his words and images through a refresh and of
    its file input, the formats it takes, whether the address opens it (`new=open`, a start
    that came back refused), and the note of that start."""

    action: Href
    under: Plain
    box: TextBox
    draft: Plain
    images: Plain
    accept: Plain
    open: bool = False
    note: Note | None = None
