"""`settled.jsonl` in the state folder (`records/counted.py`): one line for each decision that
a write of a task's record adds and that the owner did not take.

Every change of a task's record passes `tasks.update_held`, which gives this module the record
before and after it; a decision counts when its number is new in the write, so a record written
again adds no line. The record that a resumed task starts with, carried decisions and all, is
created and no write here. The words of a line are the decision's own `what`, `chose` and
`why`, which the task's record keeps and the pull request prints; each is one line, cut at
`LONGEST`, with no other filter. The lines of a write go in one `os.write`, so two writers never
mix their bytes, under the log's short lock, which the prune's removal of a deleted task's lines
takes too (`task_logs.py`). The count never costs a write: its failure, the lock's too, is one
line in `lem.log`, and the write stands.
"""

import importlib
import os
import sys
from typing import TYPE_CHECKING

import msgspec

from lem.kernel import folders
from lem.kernel.errors import Fault, Refusal
from lem.records.counted import Settled
from lem.records.decisions import Taken
from lem.store import task_logs

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

COUNT = task_logs.SETTLED
# The longest words a line keeps of one text (unmeasured estimate), cut with "…".
LONGEST = 500
# What the count may raise, a defect of its own too: none reaches the write. The rule of the
# linter names each kind, and only the interrupts of the process are left out.
FAILURES = (
    OSError,
    ValueError,
    TypeError,
    AttributeError,
    LookupError,
    ArithmeticError,
    msgspec.MsgspecError,
    Refusal,
    Fault,
)


def noted(state: Path, before: Record, after: Record) -> None:
    """Append the lines of the write from `before` to `after`; a failure is logged, never
    raised."""
    try:
        appended(state, settled(before, after))
    except FAILURES as error:
        logged(state, error)


def logged(state: Path, error: Exception) -> None:
    """One line in `lem.log` of Lem's home folder, else on standard error. The log's module is
    loaded here, on a failure only, as `cli/lazy.py` loads it: a call that writes a task pays
    nothing for it."""
    logs = importlib.import_module("lem.kernel.logs")
    path = state / COUNT
    said = f"lem count: {path} not written: {logs.first_line(error)}"
    try:
        logs.noted(folders.home_for_writing(os.environ), said)
    except FAILURES:
        sys.stderr.write(f"{said}\n")


def settled(before: Record, after: Record) -> tuple[Settled, ...]:
    """Each decision the write added that a level took without the owner."""
    known = {one.id for one in before.task.decisions}
    added = (one for one in after.task.decisions if isinstance(one, Taken))
    return tuple(
        Settled(
            at=one.at,
            task=after.task.slug,
            by=one.by,
            what=one_line(one.what),
            chose=one_line(one.chose),
            why=one_line(one.why),
            waited=one.waited,
        )
        for one in added
        if one.id not in known and one.by != "owner"
    )


def one_line(text: str) -> str:
    """The text on one line, at most `LONGEST` characters."""
    said = " ".join(text.split())
    if len(said) <= LONGEST:
        return said
    cut = said[: LONGEST - 1]
    return f"{cut}…"


def appended(state: Path, lines: tuple[Settled, ...]) -> None:
    """Append `lines` in one write, under the log's lock."""
    if lines:
        body = b"\n".join(map(msgspec.json.encode, lines))
        task_logs.appended(state, COUNT, body)
