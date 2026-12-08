"""The write of an answer to the ask of a change of the owner's, with Lem's question after his No on
a criterion that his help on a breaker changed (`model/asks/change_follow.py`; criterion 9 of
`docs/plans/2026-12-06-decision-pages-put-the-decision-first.md`), whose file is stored before
the one write of his answer (`taking.py`), which keeps the question with the change back.

The answer's step runs on the ask as the record stands, under the task's lock of asks, so the
question takes the task's next number: when the step records his No to a change of his that the
write records back, the question's file is stored. When the write found the record moved and
kept no question (the task ended, or the criteria were approved again meanwhile), its folder
goes again, with its file and the copies of the criterion's pictures, so the next ask of that
number finds its folder free. An answer to any other ask is written as it is, with no lock of
asks. The question carries the explainer page of the change's ask, with its line under its title.
"""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asks import recorded, stored
from lem.app.decisions.writing import Change, committed
from lem.kernel import clock, locks
from lem.model.asks import change_back, change_follow, kept, made
from lem.store import places, tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.model.asks.answering import Applied, Step
    from lem.records.asks import Ask
    from lem.records.record import Record

# The make of the write of an answer, which takes Lem's question after his No as `follow`.
type Makes = Callable[..., tuple[Change | None, Applied]]


def asked(record: Record, ask_id: str) -> Ask | None:
    """The task's ask `ask_id`, or None."""
    return next((ask for ask in record.task.asks if ask.id == ask_id), None)


def no_of(record: Record, before: Ask | None, step: Step) -> change_back.Backed | None:
    """The change, its criterion's number and the owner's No, when `step` on the ask `before`
    records his No to a change of his that the write records back; None otherwise."""
    if before is None:
        return None
    after = step(before).ask
    return change_back.backed(kept.kept(record, after), before, after)


def drafted_of(
    state: Path, record: Record, before: Ask, found: change_back.Backed
) -> change_follow.Drafted:
    """Lem's question after the owner's No to the change's ask `before`, and its Markdown;
    with the explainer of `before` and its line, when `before` names one: a criterion that makes
    the question a page made `before` one too, and no session makes a page in the write of his
    answer (`model/asks/change_follow.py`)."""
    drafted = change_follow.drafted(record, found, clock.now())
    if before.explainer is None:
        return drafted
    source = stored.text_of(state, record.task.slug, before)
    return change_follow.explained(drafted, before, source)


def stored_follow(
    state: Path, record: Record, before: Ask | None, step: Step
) -> Ask | None:
    """Lem's question of what the criterion should say, with its file stored, when `step` on
    the ask `before` records the owner's No to a change of his that the write records back;
    None otherwise."""
    found = no_of(record, before, step)
    if before is None or found is None:
        return None
    ask, text = drafted_of(state, record, before, found)
    digest = stored.stored_in(text, places.task_folder(state, record.task.slug), ask)
    return made.bound(ask, digest, replaces=None, criteria=None)


def dropped(state: Path, record: Record, follow: Ask | None) -> None:
    """Remove the stored folder of the question `follow`, its file and its pictures, when the
    saved `record` does not keep it."""
    kept_ids = {ask.id for ask in record.task.asks}
    if follow is None or follow.id in kept_ids:
        return
    stored.removed(places.task_folder(state, record.task.slug), follow)


def followed(state: Path, where: tuple[str, str], step: Step, makes: Makes) -> Applied:
    """Under the task's lock of asks: the answer `step` on the ask `where` names (the task's
    slug and the ask's id), written with Lem's question after his No when it records one."""
    record = tasks.read(state, where[0])
    follow = stored_follow(state, record, asked(record, where[1]), step)
    make = partial(makes, follow=follow)
    saved, done = committed(state, where[0], make)
    dropped(state, saved, follow)
    return done


def wrote(state: Path, where: tuple[str, str], step: Step, makes: Makes) -> Applied:
    """Write the answer `step` on the ask `where` names (the task's slug and the ask's id); on
    the ask of a change of his, under the task's lock of asks, with Lem's question after his
    No."""
    slug, ask_id = where
    ask = asked(tasks.read(state, slug), ask_id)
    if ask is None or ask.change is None:
        return committed(state, slug, partial(makes, follow=None))[1]
    with locks.held(places.task_folder(state, slug) / recorded.LOCK):
        return followed(state, where, step, makes)
