"""`lem decisions log`: a decision, written with the number the record gives it
(`decisions.cmd_log` on `main`).

A decision in the owner's name takes the proof of his word, checked in the write on the record
as it is (`owner_word.py`), and keeps it (`Taken.proof`).
"""

from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.criteria import texts, where
from lem.app.decisions import experts, owner_word
from lem.app.decisions.writing import Change, committed
from lem.kernel import clock
from lem.model.decisions import chart, first_settings, log

if TYPE_CHECKING:
    from lem.app.owner import asked_reply
    from lem.app.wiring import Ports
    from lem.records.decisions import Taken
    from lem.records.record import Record


@dataclass(frozen=True, kw_only=True, slots=True)
class Given:
    """What the call gives beside the decision: the file of its chart, and for a decision in
    the owner's name the check of the proof of his word it carries."""

    chart: str | None = None
    hear: owner_word.Hear | None = None
    answer: asked_reply.Reply | None = None


def taking(
    asked: log.Logged, given: Given, record: Record
) -> tuple[Change | None, Taken]:
    """The decision `asked` for the record as it is; in the owner's name, with his word as
    `hear` checks it (`owner_word.heard`)."""
    hear = given.hear
    if given.answer is not None:
        hear = partial(given.answer.proved, task=record.task, what=asked.what)
    if hear is not None:
        asked = owner_word.heard(asked, record, hear)
    now = clock.now()
    taken = log.taken_of(asked, len(record.task.decisions) + 1, now)
    previous = first_settings.previous(record.task, taken)
    if previous is not None:
        return None, previous
    return partial(log.logged, asked=asked, now=now), taken


def charted(path: str | None) -> str | None:
    """The chart of the file `path`, checked, or None with no file."""
    if path is None:
        return None
    named = Path(path)
    text = texts.text_of(texts.bytes_of(named, "one mermaid chart"), named)
    return chart.chart_of(text, path)


def logged(
    ports: Ports, folder: Path, slug: str, asked: log.Logged, given: Given
) -> Taken:
    """`lem decisions log SLUG ...`: the decision, its chart read from the file `given` names,
    and for `--by experts` the experts that answer here."""
    return saved(ports, folder, slug, asked, given)[0]


def acting(folder: Path, slug: str) -> where.Here:
    """The task's places, read before the command reads anything else for it, such as the
    experts' record that `--experts` names."""
    return where.acting_of(folder, slug)


def saved(
    ports: Ports, folder: Path, slug: str, asked: log.Logged, given: Given
) -> tuple[Taken, Record]:
    """The decision as `logged` writes it, with the record as it was saved; in the owner's
    name, refused unless the proof of his word holds (`owner_word.heard`). The experts that
    answer here are read only for answers on record: with none, `log.checked` refuses."""
    here = where.acting_of(folder, slug)
    asked = replace(asked, chart=charted(given.chart))
    if asked.by == "experts" and asked.answered:
        asked = replace(
            asked, advisers=experts.here(ports.harness, here.workspace.checkout)
        )
    making = partial(taking, asked, given)
    record, taken = committed(here.workspace.state, slug, making)
    return taken, record
