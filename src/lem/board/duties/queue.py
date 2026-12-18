"""Give a queued task its turn once its prerequisites land or get answers. A drop needs the owner's
word unless a part replaced it or an autonomous session decides (`behind.py`). An unread record
holds only its dependents. Take feature parts in heading order (`model/landing/order.py`).

Check the machine's load line before each turn. A live run waiting in any repository stops
further turns this tick. Show a failed read as `queue-line`. The plan limit holds turns quietly.
Wait for a list of live sessions before waking one or opening another.

Count only a `queue` wake or open since `Task.since`. A feature sync cannot end the wait. If the
woken session closes and gives up the task, open one next tick. Keep a failure visible while the
turn is due.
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
