"""What the overviews of the task's tabs share (`inputs/task/glance.py`): a command's last line
in its fold, and a commit as an overview names it.

The fold of a last line holds the line as the record has it, whole: no cut, no ellipsis, and no
markdown made of it (criterion 9 of `docs/plans/2026-12-13-each-tab-opens-with-an-overview.md`).
The test entry's last line names each text over its soft word limit, which the owner's ruling on
those limits needs, so the board folds it and never shortens it. The page escapes it and wraps
it in a monospace block (`templates/task/glance.html`, `last_line`)."""

from lem.board.inputs.task.glance import LastLine

# A commit as the overviews name it (`d43245714`), the length the hover of the checks' mark
# takes too (`views/marks.py`).
SHORT = 9


def last_line(text: str) -> LastLine | None:
    """The last line `text` in its fold, with its length in its summary; None for no line."""
    if not text:
        return None
    return LastLine(said=f"Last line, {len(text):,} characters", text=text)


def short(sha: str) -> str:
    """A commit's short form."""
    return sha[:SHORT]
