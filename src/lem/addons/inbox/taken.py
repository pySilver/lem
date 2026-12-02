"""The line that withdraws a card's question from the owner's Inbox when a pick by time answered
the card: what Lem took and when (`model/owner/picked.py`), in the place of "This question no
longer waits for the owner."."""

from typing import TYPE_CHECKING

from lem.kernel.errors import Fault, Refusal
from lem.model.owner import picked
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.records import Entry


def line(state: Path, entry: Entry) -> str | None:
    """What Lem took for the card of `entry`, by the task's record in the state folder `state`;
    None for another question, an answer of the owner's, and a record that does not read, whose
    question is withdrawn with the usual line."""
    wait = entry.wait
    if wait.kind != "card":
        return None
    try:
        task = tasks.read(state, wait.task).task
    except Refusal, Fault:
        return None
    key = wait.key.removeprefix(f"card:{wait.task}:")
    asked = next((one for one in task.questions if one.id == key), None)
    decision = (
        picked.of(task, asked.answer.decision) if asked and asked.answer else None
    )
    return picked.said(decision) if decision else None
