"""The order rule's part of the runs of the checks: which landings another open task waits for,
and the order of the machine's one line of the runs that wait for a place, with the start of a
run in it (`order.decide` calls it with `Facts.runs`).

The mark (`read`, the records of each repository of the line that read, which
`checks_wanted.marked` gives): another open task of a repository waits for a task when that task
is in the `after` of a queued task, or is the repair a task blocked because the base is red waits
for (`red_base.after_of`, which names a repair also when it has no record). Each landing whose
task the tasks of its repository wait for is marked `wanted`; a test run never is, and a
repository with no records given waits for none. With no `read`, the entries keep the mark they
were given.

The order: each kind of run, the landings and the test runs, is a line of its own, and within a
kind a run that is `wanted` goes first, then the run whose wait began first, then by the task and
the repository, so that every run reads the same first. The first of each kind gets `start`, or
`place` when the places of its kind (`room`, of the kind of the run that looks, `own`) are all
held; each other run gets `behind`, with the first of its kind and why it goes first: `wanted`,
`longer` when its wait began earlier, else `first`. A run of the other kind than `own` is judged
with no count of places, which only its own look reads. The landings' steps go before the test
runs', and the steps carry each run's whole entry, as the mark left it.
"""

from itertools import chain, groupby
from operator import attrgetter

from msgspec.structs import replace

from lem.model.landing.line_records import Entry, Line, Room
from lem.model.landing.order_step import Step, Steps
from lem.model.task import red_base
from lem.records.base import Frozen
from lem.records.record import Record

FIRST = "it is first of its kind in the line"
FREE = "it is first of its kind in the line, and a place of its kind is free"


class Repository(Frozen, frozen=True, kw_only=True):
    """The records of one repository of the line that read: its main checkout, as the entries
    name it, and the readable records of its tasks."""

    repo: str
    records: tuple[Record, ...] = ()


class Runs(Frozen, frozen=True, kw_only=True):
    """The runs of the machine's line that wait (`line`), the run that looks (`own`) with the
    places of its kind (`room`, None when the machine counts none), and the records of each
    repository of the line that read (`read`), from which the rule marks the landings another
    task waits for; None keeps the mark of each entry."""

    line: Line = ()
    own: Entry | None = None
    room: Room | None = None
    read: tuple[Repository, ...] | None = None


def ran(runs: Runs) -> Steps:
    """The step of each run of the line, the landings' first, each kind in its order."""
    read = runs.read
    line = runs.line if read is None else marked(runs.line, read)
    kinds = groupby(ranked(line), key=attrgetter("test"))
    steps = (kind_steps(tuple(kind), runs) for _, kind in kinds)
    return tuple(chain.from_iterable(steps))


def ranked(line: Line) -> list[Entry]:
    """The runs of `line`, the landings first, then the test runs, each kind first first."""
    found = sorted(line, key=attrgetter("since", "task", "repo"))
    # Python's sort is stable, also in reverse: the second sort puts each wanted run first, and
    # the third the landings before the test runs, each keeping the order of the sort before it.
    found.sort(key=attrgetter("wanted"), reverse=True)
    found.sort(key=attrgetter("test"))
    return found


def marked(line: Line, read: tuple[Repository, ...]) -> Line:
    """Each entry of `line` marked `wanted` when it is a landing whose task the tasks of its
    repository wait for, by the records of `read`; never a test run."""
    named = {repository.repo: waits(repository) for repository in read}
    return tuple(replace(entry, wanted=wanted(entry, named)) for entry in line)


def wanted(entry: Entry, named: dict[str, frozenset[str]]) -> bool:
    """Whether `entry` is a landing whose task the tasks of its repository wait for (`named`,
    by repository); a test run never is, and a repository not named waits for none."""
    if entry.test:
        return False
    return entry.task in named.get(entry.repo, frozenset())


def waits(repository: Repository) -> frozenset[str]:
    """The tasks the tasks of `repository` wait for: the union of `red_base.after_of` over its
    records."""
    return frozenset(chain.from_iterable(map(red_base.after_of, repository.records)))


def kind_steps(kind: Line, runs: Runs) -> Steps:
    """The steps of the runs of one kind, first first: the first starts or waits for a place,
    each other waits behind it."""
    head, *others = kind
    behind = (
        Step(subject=one, step="behind", why=why(head, one), first=head)
        for one in others
    )
    return (first_step(head, runs), *behind)


def first_step(head: Entry, runs: Runs) -> Step:
    """The step of the first run of its kind: `place` while every place of its kind is held,
    else `start`. Only the run that looks gives the places of its kind."""
    own = runs.own
    looks = own is not None and own.test == head.test
    room = runs.room if looks else None
    if room is None:
        return Step(subject=head, step="start", why=FIRST)
    if room.held >= room.places:
        held = f"each of the {room.places} places of its kind is held"
        return Step(subject=head, step="place", why=held, held=room.held)
    return Step(subject=head, step="start", why=FREE)


def why(first: Entry, own: Entry) -> str:
    """Why `first` goes before `own`, a run of its kind, in the line, in the words of
    `checks_said.Behind`."""
    if first.wanted and not own.wanted:
        return "wanted"
    return "longer" if first.since < own.since else "first"
