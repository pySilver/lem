"""What a task the board starts is opened with (`serve.act_start` on `main`): the backlog item the
form names, by its path from the main checkout, or the owner's words, the first five plain words
of which name it, with his line breaks kept and a line after them that names the images he sent
(`staging.py`).
"""

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from lem.app.tasks.opening import Asked as Opening
from lem.board.acts import slugs
from lem.kernel.errors import Refusal
from lem.model.task import claim
from lem.store.reviewer_items import FROM_CHECKOUT

if TYPE_CHECKING:
    from lem.board.acts.asked import Asked
    from lem.records.record import Record

# The longest words of a new task, in characters (`serve.WORDS_CHARS` on `main`).
WORDS_CHARS = 2000
# The folders a task starts from: the backlog's and the reviewer's.
ITEM_FOLDERS = ("docs/backlog", FROM_CHECKOUT.as_posix())


def reviewer_path(path: str) -> bool:
    """Whether an item's path is in the reviewer's folder."""
    return str(PurePosixPath(path).parent) == FROM_CHECKOUT.as_posix()


def item_of(asked: Asked, every: tuple[Record, ...]) -> Opening:
    """The task of the backlog item the form names; refused for a path outside the backlog."""
    path = asked.given.path.strip()
    parent = str(PurePosixPath(path).parent)
    if parent not in ITEM_FOLDERS or not path.endswith(".md"):
        why = f"{path} is no item of the backlog: nothing was started."
        raise Refusal("item", why, "read the backlog again")
    slug = slugs.item_slug(path, every)
    return Opening(slug=slug, ask=path, backlog_item=path)


def named(given: str) -> tuple[str, str]:
    """The owner's words with each of his line breaks, at most WORDS_CHARS, and the slug their
    first plain words make; refused when they have no plain letter or digit. A line keeps its
    words as he typed them, with no spaces at its end, and the text none at its start or end."""
    lines = (line.rstrip() for line in given.strip().splitlines())
    words = "\n".join(lines)[:WORDS_CHARS]
    slug = slugs.slug_of(words)
    if not slug:
        why = (
            "Type a few words that say what the task is, with a plain letter or digit "
            "(a to z, 0 to 9): they are its ask, and its first words its name."
        )
        raise Refusal("words", why, "begin with such a word")
    return words, slug


def words_of(asked: Asked, every: tuple[Record, ...], files: str = "") -> Opening:
    """The task of the owner's words, its ask the words and then the line `files` that names
    his images, if any; refused for no words, and for a slug a task runs."""
    words, slug = named(asked.given.words)
    found = slugs.by_slug(every).get(slug)
    if found is not None and found.status not in claim.ENDED:
        why = f"{slug} is a task already, and it is {found.status}."
        raise Refusal("task-runs", why, "say the new one in other words")
    ask = f"{words}\n{files}" if files else words
    return Opening(slug=slug, ask=ask)


def opening_of(asked: Asked, every: tuple[Record, ...], files: str = "") -> Opening:
    """What the task opens with: the item the form names, else the owner's words and the line
    `files` that names his images."""
    if asked.given.path:
        return item_of(asked, every)
    return words_of(asked, every, files)
