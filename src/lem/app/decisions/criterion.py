"""`lem decisions criterion`: a change of an approved criterion in the build, written with the
number the record gives it, and the criteria as they stand after it (`decisions.cmd_criterion`
on `main`).

A change that the owner's help on a breaker led to is recorded with Lem's ask of his one Yes or
No on it, in the same write (`app/asks/change_ask.py`): the command gives the ask's id and the
line the session says of it. `--typed` and `--explainer` go with such a change only: on any
other each is refused."""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import change_ask, change_put
from lem.app.criteria import where
from lem.app.decisions.writing import Change, written
from lem.kernel import clock
from lem.model.decisions import changes, criterion
from lem.records.base import Frozen
from lem.records.decisions import Decision

if TYPE_CHECKING:
    from pathlib import Path

    from lem.ports.plannotator import Plannotator
    from lem.records.record import Record


class Criteria(Frozen, frozen=True, kw_only=True):
    """A criterion's change as recorded, and the criteria as they stand after it; for a change
    of the owner's help on a breaker, the ask of his Yes or No on it and the line the session
    says of it."""

    change: Decision
    criteria: tuple[str, ...]
    ask: str | None = None
    say: str | None = None


def changing(asked: criterion.Asked, record: Record) -> tuple[Change, Criteria]:
    """The criterion change `asked` for the record as it is, and the criteria it gives."""
    change = partial(criterion.recorded, asked=asked, now=clock.now())
    after = change(record)
    made = after.task.decisions[-1]
    expected = changes.changes_of(after.task).expected or ()
    return change, Criteria(change=made, criteria=expected)


def recorded(
    folder: Path,
    slug: str,
    asked: criterion.Asked,
    asking: tuple[change_put.Asking, Plannotator],
) -> Criteria:
    """`lem decisions criterion SLUG ...`: the change, and the criteria it gives; with the
    ask of the owner's Yes or No when his help on a breaker led to it, which `asking` puts in
    its place (where his help was typed, the session that runs the command, and his
    Inbox)."""
    state = where.acting_of(folder, slug).workspace.state
    if not change_ask.helped(state, slug, asked.decision):
        if asking[0].typed:
            raise criterion.no_help("typed")
        if asking[0].explainer.name is not None:
            raise criterion.no_help("explainer")
        return written(state, slug, partial(changing, asked))
    done = change_put.put(state, slug, asked, *asking)
    expected = changes.changes_of(done.record.task).expected or ()
    return Criteria(change=done.change, criteria=expected, ask=done.ask, say=done.say)
