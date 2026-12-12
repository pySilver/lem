"""A duty of the board server: the turn of a task queued after others, once each of them landed
or was answered (`open … queue` and `wake … queue` of `serve.duties` on `main`), and while no
run waits in the machine's load line, the line of the runs that wait for their turn and a place
(`load.line` of the gate, `app/landing/checks_gate.py`).

A turn, an open or a wake alike, waits while a run of any repository, a landing's checks or a
test run, waits in that line (`checks_queue.waits`): the line is read again just before each
turn, and a run that waits ends the tick's turns, so a run that joined during the open of one
queued task holds the turn of the next. A run whose process ended is no entry, and a run that
lives holds the turn; a test run that an agent started ends at its time limit of 30 minutes
(`checks_group.LIMIT`) and frees its place, so a run that waits behind hung test runs takes a
place and leaves the line once their limit stopped them. The read waits for `load.lock` 5
seconds at most; then no turn comes on that tick, and the board shows the problem `queue-line`
until a read finishes or no turn is owed. A failed open or wake shows its cause on the board
until the task gets its turn or no longer waits for it. A turn waits the same way, with no board
problem, while the record of the wait for the plan limit lists a pane (`limit_hold.holds`).

The queued task gets one wake for its wait: its live session (the one its ask was typed in,
which the owner may keep selected, so that its close never comes) gets the line, and with none
alive a session opens. A wait begins when the task became queued (`Task.since`), so a task
queued again behind another task waits anew. Only a `queue` wake or open since then is its
turn: a feature's `sync` wakes while it waits (`sync.py`) never stand for its end. Nothing
happens while the terminal cannot say which sessions live. A `queue` wake that a close of the
woken session follows is no turn: the owner's own session of a here shape, woken in the seconds
before the close that lets it go, carries the task no more (`log.carrier`), and the next tick
opens a session. A dropped prerequisite waits for the owner's word unless another part took its
place, or the task runs without the owner and its session decides (`behind.py`). A record that
does not read holds only the turn of a task queued after it; the workspace page names it
(decision 30).

The owed turns of a look go in the order of the task folders, by slug, but the owed parts of one
feature: they take the places of that feature's owed parts in the order of
`feature_parts.parts_of`, the order of the feature's `after`, which the split writes in the order
of the part headings, then a part added later by when it opened. So when one landing frees two
parts, the part whose heading comes first gets its turn first, and a run that waits in the load
line holds the turn of the second.
"""

from typing import TYPE_CHECKING

from lem.app.landing import checks_gate, checks_queue
from lem.app.sessions import limit_hold, waking
from lem.board.duties import wakes
from lem.kernel.errors import Fault
from lem.model.task import behind, feature_parts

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
    the machine's load line. A tick that gives each turn it owes, or owes none, leaves no
    problem `LINE` on the board."""
    records = duty.records().readable
    owed = in_turn([record for record in records if turn(record, records)], records)
    forgotten(duty, owed)
    if owed and not wakes.known(duty):
        return
    if all(given(duty, record.task, patience) for record in owed):
        duty.kept.problems.pop(LINE, None)


def in_turn(owed: list[Record], every: tuple[Record, ...]) -> list[Record]:
    """The owed turns `owed` in the order they are given: each in its place, but the owed parts
    of one feature, which take the places of that feature's owed parts in the order of
    `feature_parts.parts_of`. A part whose feature's record does not read keeps its place."""
    tasks = {record.task.slug: record.task for record in every}
    ordered = list(owed)
    for slug in dict.fromkeys(record.task.part_of for record in owed):
        feature = tasks.get(slug) if slug else None
        if feature is not None:
            placed(ordered, feature)
    return ordered


def placed(ordered: list[Record], feature: Task) -> None:
    """Put the owed parts of `feature` in `ordered` in the order of `feature_parts.parts_of`,
    each in one of the places its parts hold, and leave every other record where it is."""
    places = places_of(ordered, feature)
    records = {ordered[index].task.slug: ordered[index] for index in places}
    parts = feature_parts.parts_of(feature, (one.task for one in records.values()))
    for index, part in zip(places, parts, strict=True):
        ordered[index] = records[part.slug]


def places_of(ordered: list[Record], feature: Task) -> list[int]:
    """The places in `ordered` of the records of the parts of `feature`."""
    return [
        index
        for index, record in enumerate(ordered)
        if record.task.part_of == feature.slug
    ]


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
    """Whether the queued task's turn came: it has no hold, and each task it is queued after
    ended or was replaced. An autonomous session can also open to decide a dropped task
    (`behind.session_refusal`)."""
    task = record.task
    if task.status != "queued" or task.hold is not None or not task.after:
        return False
    return behind.session_refusal(task, every) is None
