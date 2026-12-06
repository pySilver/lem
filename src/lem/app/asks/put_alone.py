"""`lem ask put SLUG --file FILE` in a task that goes alone now, by the owner's word on it or his
"busy" (`model/asks/alone_put.py`): nothing is sent and no ask is recorded; each question takes
its recommended option as a decision of Lem's, with the owner's merge mark, in one write; the pull
request's text takes the picks at once when one is on record (`app/landing/text_now.py`); and the
picks go back to the session.

When the task went alone after the session's first check, the write that records the ask takes it
instead, and the command says the same (`put_taken.py`).
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.decisions.writing import committed
from lem.app.landing import text_now
from lem.kernel import clock
from lem.model.asks import alone_put
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.app.decisions.writing import Change
    from lem.model.asks.reading import Parsed
    from lem.records.busy import Busy
    from lem.records.record import Record
    from lem.store.places import Workspace

SAY = "{0} goes alone: Lem sent the owner nothing and took the recommended option of each question"


class Took(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What the command says in a task that goes alone: each question Lem took for the owner,
    the line the session says, why the pull request's newer text waits, when it does, and each
    question, by its key `ASK/N`, whose guess the session owes (`put_taken.py`)."""

    picks: tuple[alone_put.Taken, ...]
    say: str
    text_waits: tuple[str, ...] = ()
    guesses_due: tuple[str, ...] = ()


def making(
    record: Record, *, parsed: Parsed, busy: Busy | None
) -> tuple[Change, tuple[alone_put.Taken, ...]]:
    """The write of the picks on the record as it is, as `app/decisions/writing.py` takes it."""
    after, picks = alone_put.taken(record, parsed, busy, clock.now())
    return (lambda _same: after), picks


def said(slug: str, picks: tuple[alone_put.Taken, ...]) -> str:
    """The line the session says: each question with the option Lem took and its decision."""
    listed = "; ".join(
        f'{one.prompt} "{one.chose}" (decision {one.decision})' for one in picks
    )
    return f"{SAY.format(slug)}: {listed}."


def took(workspace: Workspace, slug: str, parsed: Parsed, busy: Busy | None) -> Took:
    """Take each question of the ask `parsed` for the owner in the task `slug`."""
    make = partial(making, parsed=parsed, busy=busy)
    picks = committed(workspace.state, slug, make)[1]
    return Took(
        picks=picks,
        say=said(slug, picks),
        text_waits=text_now.edited(workspace, slug),
    )
