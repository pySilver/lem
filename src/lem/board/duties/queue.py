"""A duty of the board server: the turn of a queued task, once each task before it landed or was
answered. A dropped one waits for the owner's word unless a part took its place or the task runs
without the owner and its session decides (`behind.py`). A record that does not read holds only
the tasks queued after it. A feature's parts take their turns in heading order
(`model/landing/order.py`).

The machine's load line is read before each turn, and a live run that waits in it, of any
repository, ends the tick's turns. A read that fails shows as `queue-line`; the plan limit holds
turns with no problem shown. No session is woken or opened while the list of live ones is unknown.

Only a `queue` wake or open since `Task.since` is a turn; a feature's sync never ends the wait.
When the woken session closes and lets the task go, the next tick opens one. A failure stays on
the board while the turn is owed.
"""

from typing import TYPE_CHECKING

from lem.app.landing import checks_gate, checks_queue
from lem.app.sessions import limit_hold, waking
from lem.board.duties import wakes
from lem.kernel.errors import Fault
from lem.model.landing import order

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from lem.board.duties.context import Duty
    from lem.records.record import Record
    from lem.records.task import Task

# The wakes and opens that give a queued task its turn.
TURN = ("queue",)
# The board's problem of a read of the load line that waited its bound for `load.lock`.
LINE = "queue-line"
START = "queue-start:"
PATIENCE = checks_queue.Patience()


def tick(duty: Duty, patience: checks_queue.Patience = PATIENCE) -> None:
    """Give its turn to each queued task whose tasks before it ended, while no run waits in
    the machine's load line, in the order the rule gives the turns (`order.decide`). A tick that
    gives each turn it owes, or owes none, leaves no problem `LINE` on the board."""
    records = duty.records().readable
    by_slug = {record.task.slug: record for record in records}
    turns = order.decide(order.Facts(queued=records)).of("turn")
    owed = [by_slug[slug] for slug in turns]
    forgotten(duty, owed)
    if owed and not wakes.known(duty):
        return
    if all(given(duty, record.task, patience) for record in owed):
        duty.kept.problems.pop(LINE, None)


def given(duty: Duty, task: Task, patience: checks_queue.Patience) -> bool:
    """Wake the queued task's session for its turn, once for its wait, when no run waits in
    the load line; whether the tick's turns go on. The wake is on record at the moment the
    wait began when that is later than the tick's, so the next tick finds it."""
    if wakes.since(duty, task.slug, task.since, TURN, unclosed=True):
        duty.kept.problems.pop(f"{START}{task.slug}", None)
        return True
    if not clear(duty, patience) or limit_hold.holds(duty.here):
        return False
    aim = waking.Aim(why="queue", since=task.since)
    wakes.aimed(duty, task.slug, aim, problem=f"{START}{task.slug}")
    return True


def failures(problems: Mapping[str, str]) -> dict[str, str]:
    """The failed queue turns by task, from the board's problems."""
    return {
        key.removeprefix(START): line
        for key, line in problems.items()
        if key.startswith(START)
    }


def forgotten(duty: Duty, owed: Sequence[Record]) -> None:
    """Clear a start failure when no turn is due or a session already got that turn."""
    waiting = {record.task.slug: record.task.since for record in owed}
    for slug in failures(duty.kept.problems):
        since = waiting.get(slug)
        if since is None or wakes.since(duty, slug, since, TURN, unclosed=True):
            duty.kept.problems.pop(f"{START}{slug}", None)


def clear(duty: Duty, patience: checks_queue.Patience) -> bool:
    """Whether no run waits in the load line of Lem's home folder now. A read that waited its
    bound for `load.lock` shows the problem `LINE`, and any read that finishes clears it."""
    home = duty.here.home
    if home is None:
        raise Fault(f"the duties of {duty.name} have no home folder of Lem")
    lock = home / checks_gate.LOCK
    found = checks_queue.waits(home / checks_gate.LINE, lock, patience)
    if found is None:
        duty.show(
            LINE,
            f"the board's read of the load line waited {patience.bound:g} seconds for "
            f"{lock}, so no queued task gets its turn now; the next look reads it again",
        )
        return False
    duty.kept.problems.pop(LINE, None)
    return not found


def turn(record: Record, every: tuple[Record, ...]) -> bool:
    """Whether the queued task's turn came, as the rule says (`order.decide`): it has no hold,
    and each task it is queued after ended or was replaced. An autonomous session can also open
    to decide a dropped task (`behind.session_refusal`)."""
    known = any(one is record for one in every)
    facts = order.Facts(queued=every if known else (*every, record))
    return record.task.slug in order.decide(facts).of("turn")
