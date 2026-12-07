"""The lead's summary of a plan that waits for the owner's read (`lem task plan-waits SLUG --summary
FILE`; criterion 8 of `docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`): checked,
then copied as `plan-summary.md` of the task's folder, which the board's server shows under the
plan's question in his Inbox (`addons/inbox/summary.py`).

It holds 300 words at most outside its closed folds (`model/asks/words_read.py`, `WHOLE`), no
`<details>` fold left open (`words_read.balanced`), and no code fence left open, which would cover
the rest of the message in the owner's Inbox (`model/criteria/inbox_fences.py`).
"""

from typing import TYPE_CHECKING

from lem.kernel import files
from lem.kernel.errors import Refusal
from lem.model.asks import words_read
from lem.model.criteria import inbox_fences
from lem.store import places

if TYPE_CHECKING:
    from pathlib import Path

# The lead's summary of the plan in the task's folder, which the plan's message shows.
SUMMARY = "plan-summary.md"
FIX = (
    "write what the plan builds, its number of tasks, whether it gets the full review before "
    "the merge, and a chart where it branches, in 300 words or fewer outside closed folds "
    "(<details> with no open), and run this again"
)


def text_of(path: Path) -> str:
    """The text of the summary's file `path`; refused when it does not read or is empty."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError, UnicodeError:
        raise Refusal("plan-summary", f"{path} does not read as a text", FIX) from None
    if not text.strip():
        raise Refusal("plan-summary", f"{path} is empty", FIX)
    return text


def checked(path: Path) -> str:
    """The lead's summary in the file `path`, checked: it reads, each fold of it closes, it
    holds 300 words at most outside its closed folds, and no code fence of it stays open."""
    text = text_of(path)
    words_read.balanced(text, f"{path}: the summary", "summary-words")
    count = words_read.counted(text)
    if count > words_read.WHOLE:
        raise Refusal(
            "summary-words",
            f"{path}: the summary has {count} words outside its closed folds, "
            f"{words_read.WHOLE} at most",
            FIX,
        )
    inbox_fences.checked(text, str(path))
    return text


def kept(state: Path, slug: str, path: Path) -> None:
    """Check the summary in the file `path`, and copy it into the folder of the task `slug`."""
    text = checked(path)
    files.write_whole(places.task_folder(state, slug) / SUMMARY, text.encode())
