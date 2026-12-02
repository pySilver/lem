"""`lem criteria grill SLUG done`: an agent's end on the task's record (`stages/interview.md`,
step 5). It reads the agent's answer file and keeps its obstacles and its view, or refuses an
answer with a part missing and writes nothing.
"""

from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import where
from lem.app.decisions.writing import written
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.criteria import grill_form, grill_rows, grilling

if TYPE_CHECKING:
    from lem.app.decisions.writing import Change
    from lem.records.grilling import Grill
    from lem.records.record import Record


def answer_of(path: Path) -> str:
    """The agent's answer file as text; refused when it does not read."""
    try:
        return path.read_text(encoding="utf-8")
    except OSError, UnicodeError:
        raise Refusal(
            grill_rows.CODE,
            f"the answer {path} does not read as a UTF-8 file",
            grill_rows.FIX,
        ) from None


def end_of(text: str, name: str, record: Record) -> tuple[Change, Grill]:
    """The end of the agent `name` with the answer `text`, on the record as it is."""
    found = record.task.criteria.grilling
    read = grill_form.found_of(text, found.criteria if found else 0)
    task, done = grilling.ended(record.task, name, read, clock.now())
    return partial(replace, task=task), done


def ended(folder: Path, slug: str, name: str, answer: str) -> Grill:
    """`lem criteria grill SLUG done --seat NAME --file ANSWER`."""
    state = where.here_of(folder, slug).workspace.state
    return written(state, slug, partial(end_of, answer_of(Path(answer)), name))
