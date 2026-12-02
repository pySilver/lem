"""The document of each pick by time of the task (`model/decisions/event.py`): read from the
task's folder for `propose`, whose gate refuses one that is not whole, and held whole in the
pull request's text, folded, under the line of its reasons that names the pick."""

from typing import TYPE_CHECKING

from lem.app.asking import event_text
from lem.app.landing.pr_inputs import Block
from lem.model.owner import picked

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.propose_facts import Facts
    from lem.records.record import Record


def texts(folder: Path, record: Record) -> tuple[tuple[int, str], ...]:
    """The text of each pick's document in the task's folder `folder`, by the pick's number,
    each written again with Lem's facts when it is not there; "" for one that still does not
    read."""
    found = []
    for decision in picked.picks(record.task):
        event_text.again(folder, record.task, decision)
        path = folder / picked.document(decision)
        try:
            text = path.read_text(encoding="utf-8")
        except OSError, UnicodeError:
            text = ""
        found.append((decision.id, text))
    return tuple(found)


def blocks(facts: Facts) -> tuple[Block, ...]:
    """Each document, whole, folded under its name."""
    return tuple(
        Block(
            lines=(
                "<details>",
                f"<summary>The event of decision {number}, event-{number}.md</summary>",
                "",
                text.strip(),
                "",
                "</details>",
            )
        )
        for number, text in facts.events
        if text.strip()
    )
