"""`questions.jsonl` in the state folder (`records/counted.py`): the lines of one write of a
task's record, appended after the write.

Every change of a task's record passes `tasks.update_held`, so the lines come from the record
before and after it: a wait of the owner that began or ended (`count_waits.py`), a card asked
or answered, a decision a level took without him, and his merge (`count_cards.py`). That his
merge began is the merge agent's read, which only the landing's world tells
(`app/landing/mergeread.py`). A record that a resumed task starts with is no write here: its
breaker counts at its end. A writer appends the lines of a write in one `os.write`, so two
writers never mix their bytes.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.kernel import clock, files
from lem.store import count_cards, count_waits

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.records.counted import Line
    from lem.records.record import Record

COUNT = "questions.jsonl"


def noted(state: Path, before: Record, after: Record) -> None:
    """Append the lines of the write from `before` to `after`, if it has any."""
    appended(
        state,
        (
            *count_waits.waits(before, after, moment(before, after)),
            *count_cards.cards(before.task, after.task),
            *count_cards.settled(before.task, after.task),
            *count_cards.merged(before, after),
        ),
    )


def moment(before: Record, after: Record) -> datetime:
    """The moment of the write: that of the newest entry it added to the journal, or now."""
    added = after.journal[len(before.journal) :]
    return added[-1].at if added else clock.now()


def appended(state: Path, lines: tuple[Line, ...]) -> None:
    """Append `lines` in one write."""
    if lines:
        body = b"\n".join(map(msgspec.json.encode, lines))
        files.append_frame(state / COUNT, body)
