"""The draft of an explainer page and its Markdown version, as the skill made them: read, checked
and folded into one page that Lem writes whole (`model/task/explainer_fold.py`), and the Markdown
read back out of a page.

The page the skill made is a draft that Lem reads and places, so no reader (the Inbox, the board)
reads a file while it changes. Both files are read as bytes and decoded as UTF-8 with no change
of line ends. A draft that is missing, that is no UTF-8 text, a page that is no HTML or has no
`</body>`, and an empty Markdown version are refused, and nothing is written.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal
from lem.model.task import explainer_fold

if TYPE_CHECKING:
    from pathlib import Path

CODE = "explainer-draft"
FIX = (
    "make the page again with the skill plannotator-visual-explainer, with its Markdown "
    "version in a file of its own, then run the command again"
)


def text_of(path: Path, what: str) -> str:
    """The text of the draft at `path`, decoded as UTF-8 with its line ends as they are;
    refused when it does not read."""
    try:
        body = path.read_bytes()
    except OSError as error:
        raise Refusal(CODE, f"the {what} {path} does not read: {error}", FIX) from None
    try:
        return body.decode("utf-8")
    except UnicodeDecodeError as error:
        raise Refusal(
            CODE, f"the {what} {path} is no UTF-8 text: {error}", FIX
        ) from None


def folded(page: Path, markdown: Path) -> bytes:
    """The page of the draft `page` with the Markdown of `markdown` in its fold, as the bytes
    Lem writes; refused for a draft it cannot take."""
    text = text_of(page, "page")
    words = text_of(markdown, "Markdown version")
    why = explainer_fold.fault(text, words)
    if why is not None:
        raise Refusal(CODE, f"the page {page} is refused: {why}", FIX)
    return explainer_fold.folded(text, words).encode("utf-8")


def markdown_in(path: Path) -> str | None:
    """The Markdown version the page at `path` holds, word for word; None when the page has
    none or does not read."""
    try:
        text = path.read_bytes().decode("utf-8")
    except OSError, UnicodeDecodeError:
        return None
    return explainer_fold.markdown_of(text)
