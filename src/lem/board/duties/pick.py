"""A duty of the board server: the pick by time (`model/owner/pick.py`). While the owner's
`[auto_pick]` is on, each open card that "Waits for you" shows, whose task is past his yes, is
taken when it waited his minutes with no message of his (`app/owner/auto_pick.py`), or with the
test switch on; one card of a task at a time, the oldest first.

The pick writes the recommended option where the card's own wait reads an answer
(`app/asking/taken.py`): the session's `lem ask` ends with it, and the session goes on. The
server neither wakes nor types into the session. A pick that fails waits `memory.RETRY` before
its next try, with one line in the server's log.
"""

import os
from typing import TYPE_CHECKING

from lem.app.asking import taken
from lem.app.owner import auto_pick, looking
from lem.kernel import paths
from lem.kernel.errors import Fault, Refusal
from lem.model.owner import pick, picked, waiting

if TYPE_CHECKING:
    from datetime import datetime

    from lem.board.duties.context import Duty
    from lem.records.questions import Question
    from lem.records.task import Task

# A task, and the ids of its cards that "Waits for you" shows.
type Shown = tuple[Task, set[str | None]]


def tick(duty: Duty) -> None:
    """Take the card due now of each task, while the owner's rule is on."""
    home = duty.here.home or paths.home(os.environ)
    rule = auto_pick.rule(home, os.environ)
    if rule.minutes is not None:
        picked_in(duty, rule, auto_pick.last_heard(home))


def picked_in(duty: Duty, rule: pick.Rule, heard: datetime | None) -> None:
    """Take the card due now of each task of the workspace, by the rule `rule` and the
    moment of his last message `heard`."""
    seen = looking.looked(duty.here, duty.now)
    for task, cards in shown(seen, duty.now):
        asked = pick.first(rule, task, cards, heard, duty.now)
        if asked is not None:
            took(duty, task.slug, asked)


def shown(seen: looking.Looked, now: datetime) -> list[Shown]:
    """Each task, with the ids of its cards that "Waits for you" shows now."""
    rows = waiting.rows(seen.looks, away=seen.presence.away, now=now)
    cards = {(row.task, row.card) for row in rows if row.kind == "card"}
    tasks = [look.record.task for look in seen.looks]
    return [
        (task, {card for slug, card in cards if slug == task.slug}) for task in tasks
    ]


def took(duty: Duty, slug: str, asked: Question) -> None:
    """Take the card for the task `slug`, unless its pick failed within the retry's wait; the
    line of the pick, or why it failed, goes to the server's log."""
    key = ("pick", slug, asked.id)
    if not duty.kept.due(key, duty.now):
        return
    try:
        decision = taken.take(duty.here.folder(slug), asked, duty.now)
    except (Refusal, Fault) as error:
        duty.kept.ended(key, duty.now, ran=False)
        duty.say(f"the pick by time of {asked.id} of {slug} failed: {error}")
        return
    duty.kept.ended(key, duty.now, ran=True)
    duty.say(f"{slug}: {picked.said(decision)}")
