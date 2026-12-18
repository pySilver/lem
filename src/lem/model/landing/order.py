"""The one order rule of the open tasks: `decide` gives each open task and each run its next step
from the caller's `Facts`, so that no caller keeps an order decision of its own. The rule is
pure: no file, no clock, no process, each fact an argument; and it imports no module of the
model that calls it, so that no import cycle forms.

A queued task waits for all its dependencies; without the owner, its session can decide a drop
once the others end. Turns come before waits, and a feature's free parts go in the order of
`feature_parts.parts_of`, so one landing can free two in heading order. A run on a moved base
ranks first, then the oldest authority, then the slug. Only the holder tries a merge; with no
holder, the tasks checked on the current base go first. `order_runs.py` keeps a whole entry for
each run, since a task can have more than one.
"""

from operator import attrgetter
from typing import TYPE_CHECKING

from lem.model.landing.line_records import Entry
from lem.model.landing.order_runs import Runs, ran
from lem.model.landing.order_step import Kind, Step, Steps
from lem.model.task import behind, feature_parts
from lem.records.base import Frozen, Moment, Slug
from lem.records.record import Record

if TYPE_CHECKING:
    from lem.records.task import Task

TURN = "each task it is queued after landed or was answered, or its session decides a dropped one"
MOVED = "in its run of the checks on the moved base, it keeps the front until it merges or leaves"
OLDEST = "its first authority is the oldest of the merge line"
HOLDS = "it holds the front of the merge line"
CURRENT = "its checks passed on the base as it is now"
STALE = "it needs new checks on the base as it is now"


class Lined(Frozen, frozen=True, kw_only=True):
    """A task whose authority may hold the front of the merge line: its slug, the moment of its
    first authority, and whether it is in its run of the checks on the moved base."""

    slug: Slug
    at: Moment
    moved: bool = False


class Tried(Frozen, frozen=True, kw_only=True):
    """An open task the server may try to merge, or a task whose next step may wait behind the
    front, and whether its checks passed on the base as it is now."""

    slug: Slug
    current: bool = False


class Facts(Frozen, frozen=True, kw_only=True):
    """What a caller read, each part empty by default: the records of the repository for the
    queue's turn (`queued`); the tasks whose authority may hold the front (`lined`); the open
    tasks the server may try, in the caller's order (`tried`); the holder of the front, when the
    caller has it already (`front`); the machine's line of the runs that wait, with the run that
    looks, the places of its kind and the records of each repository of the line (`runs`)."""

    queued: tuple[Record, ...] = ()
    lined: tuple[Lined, ...] = ()
    tried: tuple[Tried, ...] = ()
    front: Slug | None = None
    runs: Runs | None = None


class Order(Frozen, frozen=True, kw_only=True):
    """The steps of the subjects given, in the order the steps go."""

    steps: tuple[Step, ...] = ()

    def of(self, kind: Kind) -> tuple[Slug, ...]:
        """The tasks whose step is `kind`, by their slugs, in the order the steps go; a run's
        step is none of them (`runs`)."""
        return tuple(
            step.subject
            for step in self.steps
            if step.step == kind and isinstance(step.subject, str)
        )

    def runs(self) -> tuple[tuple[Entry, Step], ...]:
        """The steps of the runs of the checks, each with its run's whole entry, in the order the
        steps go."""
        return tuple(
            (step.subject, step)
            for step in self.steps
            if isinstance(step.subject, Entry)
        )


def decide(facts: Facts) -> Order:
    """The step of each task and each run of `facts`, in the order the steps go: the queue's, then
    the front's, then the tries', then the runs'. The tries take the holder of the front from
    `front`, or else from the front's own steps."""
    front = Order(steps=lined(facts.lined))
    holder = facts.front
    if holder is None:
        holder = next(iter(front.of("front")), None)
    queue = queued(facts.queued)
    tries = tried(facts.tried, holder)
    runs = () if facts.runs is None else ran(facts.runs)
    return Order(steps=(*queue, *front.steps, *tries, *runs))


def held_back(slug: Slug, front: Slug | None) -> bool:
    """Whether the task waits behind the holder of the front (`front`): the step the rule gives
    it as the one task tried is `behind`."""
    asked = Facts(tried=(Tried(slug=slug),), front=front)
    return bool(decide(asked).of("behind"))


def lined(given: tuple[Lined, ...]) -> Steps:
    """The step of each task whose authority may hold the front: `front` for the one in its run
    on the moved base, else for the oldest first authority, else for the first slug; `behind`
    for each other, in that order."""
    # Python's sort is stable, also in reverse: the second sort puts each task in its run on the
    # moved base first, and keeps the order of the first sort inside each group.
    ranked = sorted(given, key=attrgetter("at", "slug"))
    ranked.sort(key=attrgetter("moved"), reverse=True)
    if not ranked:
        return ()
    head, *others = ranked
    rest = tuple(Tried(slug=one.slug) for one in others)
    first = Step(
        subject=head.slug,
        step="front",
        why=MOVED if head.moved else OLDEST,
    )
    return (first, *tried(rest, head.slug))


def tried(given: tuple[Tried, ...], holder: Slug | None) -> Steps:
    """The step of each task the server may try: while `holder` holds the front, `try` for it
    alone and `behind` for each other; else `try` for each, a passed run on the base as it is now
    first, the order given kept inside each group."""
    if holder is None:
        ranked = sorted(given, key=attrgetter("current"), reverse=True)
        return tuple(
            Step(
                subject=one.slug,
                step="try",
                why=CURRENT if one.current else STALE,
            )
            for one in ranked
        )
    held = f"{holder} holds the front of the merge line"
    tries: list[Step] = []
    waited: list[Step] = []
    for one in given:
        if one.slug == holder:
            tries.append(Step(subject=one.slug, step="try", why=HOLDS))
        else:
            waited.append(Step(subject=one.slug, step="behind", why=held))
    return (*tries, *waited)


def queued(every: tuple[Record, ...]) -> tuple[Step, ...]:
    """The step of each queued task of `every`: the turns first, in the order they are given,
    then the waits, each with its why."""
    judged = [
        (record.task, refused(record.task, every))
        for record in every
        if record.task.status == "queued"
    ]
    turns = in_turn([task for task, why in judged if why is None], every)
    return (
        *(Step(subject=task.slug, step="turn", why=TURN) for task in turns),
        *(
            Step(subject=task.slug, step="wait", why=why)
            for task, why in judged
            if why is not None
        ),
    )


def refused(task: Task, every: tuple[Record, ...]) -> str | None:
    """Why the queued task's turn has not come, or None when it came: a hold keeps it, it is
    queued after no task, or a task it waits for still runs or was dropped
    (`behind.session_refusal`)."""
    hold = task.hold
    if hold is not None:
        kind = hold.__struct_config__.tag
        return f"{task.slug} is held ({kind}): its turn waits"
    if not task.after:
        return f"{task.slug} is queued after no task"
    found = behind.session_refusal(task, every)
    return None if found is None else found.why


def in_turn(owed: list[Task], every: tuple[Record, ...]) -> list[Task]:
    """The owed turns `owed` in the order they are given: each in its place, but the owed parts
    of one feature, which take the places of that feature's owed parts in the order of
    `feature_parts.parts_of`. A part whose feature's record is not in `every` keeps its place."""
    tasks = {record.task.slug: record.task for record in every}
    ordered = list(owed)
    for slug in dict.fromkeys(task.part_of for task in owed):
        feature = tasks.get(slug) if slug else None
        if feature is not None:
            placed(ordered, feature)
    return ordered


def placed(ordered: list[Task], feature: Task) -> None:
    """Put the owed parts of `feature` in `ordered` in the order of `feature_parts.parts_of`,
    each in one of the places its parts hold, and leave every other task where it is."""
    places = places_of(ordered, feature)
    found = {ordered[index].slug: ordered[index] for index in places}
    parts = feature_parts.parts_of(feature, found.values())
    for index, part in zip(places, parts, strict=True):
        ordered[index] = part


def places_of(ordered: list[Task], feature: Task) -> list[int]:
    """The places in `ordered` of the parts of `feature`."""
    return [index for index, task in enumerate(ordered) if task.part_of == feature.slug]
