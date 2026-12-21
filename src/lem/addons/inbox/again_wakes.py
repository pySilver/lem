"""The server's wake of a task's live session for the owner's replies to a start again's
question, his pick of Start again or his other words, at each look of the Inbox, beside the
tasks' asks (`asks.py`). Below, a pick is any of them.

A start again's question goes as the task's own session, or as nobody when none lived
(`app/tasks/again_ask.py`), and its receipt is in `again.json`, outside the task's record. While
that file holds a question and no intent, the look reads the question's thread for his picks
(`app/tasks/again_picks.py`) and wakes the live session once with `lem: SLUG inbox` for each pick
whose question went to no session or to another one, never for a pick the Inbox brings to that
session, and never for one the task's record notes as heard (`again_picks.heard`). Each wake is
kept in the server's own record (`Record.again_woke`), which only the look writes, under its
lock, so that no session is woken twice for one pick and `again.json` gets no second writer.
A session opened less than `SETTLING` ago is not woken yet: its first steps list his picks.
Once the intent is written, the next complete look drops the task's marks.
"""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox import asks, effects
from lem.addons.inbox.records import Woke
from lem.app.tasks import again_file, again_picks
from lem.kernel.errors import Refusal
from lem.model.owner.need import ENDED

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.delivery import Delivery
    from lem.app.owner.looking import Looked
    from lem.model.owner.looks import Look, Looks
    from lem.ports.plannotator_messages import Effects

type Live = dict[str, str]
# A fresh session lists his picks itself (`lem ask show`, in the first steps of "Read, in this
# order" of `prompts/session.md`), so a wake in that time brings it the same pick twice. The 3
# minutes are an unmeasured estimate of those first steps.
SETTLING = timedelta(minutes=3)


def waiting(state: Path, look: Look) -> bool:
    """Whether the start again of the task of `look` holds a question and no intent; a file
    that does not read counts, so that the look says why."""
    task = look.record.task
    if task.status in ENDED:
        return False
    try:
        found = again_file.read_in(state, task.slug)
    except Refusal:
        return True
    return bool(again_picks.asking(found))


def pending(state: Path, seen: Looked) -> bool:
    """Whether a task's start again makes a look of the Inbox needed, with nothing else
    waiting."""
    return any(waiting(state, look) for look in seen.looks)


def stepped(delivery: Delivery, *, port: Effects, looks: Looks, live: Live) -> None:
    """The tasks' asks (`asks.acted`), then the wakes for his picks, then the server's take
    of his picks of the answered tasks whose sessions are gone (`asks.picks`)."""
    asks.acted(delivery, port=port, looks=looks, live=live)
    woken(delivery, port=port, looks=looks, live=live)
    asks.picks(delivery, port=port, looks=looks)


def woken(delivery: Delivery, *, port: Effects, looks: Looks, live: Live) -> None:
    """Wake each task's live session for his picks, while the look has time;
    one problem line for each refusal. The marks of a task that waits no more go."""
    held = tuple(look for look in looks if waiting(delivery.state, look))
    kept = {look.record.task.slug for look in held}
    marks = tuple(one for one in delivery.saved.again_woke if one.task in kept)
    delivery.save(msgspec.structs.replace(delivery.saved, again_woke=marks))
    for look in held:
        current = live.get(look.record.task.slug)
        if current is None or young(delivery, look):
            continue
        if not effects.due(delivery):
            return
        try:
            one(delivery, port, look, current)
        except Refusal as error:
            delivery.problem(error.why)


def young(delivery: Delivery, look: Look) -> bool:
    """Whether the session of `look` opened less than `SETTLING` before this look; with no
    session on the look, or an open after the look's moment, as `rules.grown` reads one, it is
    not."""
    if look.session is None:
        return False
    return timedelta(0) <= delivery.now - look.session.since < SETTLING


def fresh(
    delivery: Delivery, look: Look, picks: tuple[again_picks.Pick, ...], current: str
) -> tuple[str, ...]:
    """The replies of `picks` that the live session `current` has not heard: whose question
    went to no session or to another one, for which no wake reached it, and which the task's
    record does not note as heard (`again_picks.heard`)."""
    task = look.record.task
    woke = frozenset(delivery.saved.again_woke)
    return tuple(
        pick.reply
        for pick in picks
        if pick.to != current
        and Woke(task=task.slug, reply=pick.reply, session=current) not in woke
        and not again_picks.heard(pick, task.again_heard, current)
    )


def one(delivery: Delivery, port: Effects, look: Look, current: str) -> None:
    """Wake the live session `current` of the task of `look` once for his picks it has not
    heard, and keep each in the server's record."""
    slug = look.record.task.slug
    picks = again_picks.read(delivery.state, slug, port)
    replies = fresh(delivery, look, picks, current)
    if replies and delivery.wake(slug):
        marked(delivery, slug, replies, current)


def marked(
    delivery: Delivery, slug: str, replies: tuple[str, ...], current: str
) -> None:
    """The server's record with the wake of `current` for each of `replies` of the task."""
    marks = (Woke(task=slug, reply=reply, session=current) for reply in replies)
    woke = (*delivery.saved.again_woke, *marks)
    delivery.save(msgspec.structs.replace(delivery.saved, again_woke=woke))
