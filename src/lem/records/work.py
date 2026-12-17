"""The work of a task beside its landing: its spans, its plan, its investigation, its plan
talk, and a seat that another agent stood in for."""

from typing import Literal

from lem.records.base import Frozen, Moment, TaskPath

# A span's name: the lead, the fast track's one builder, a task of the plan, and the steps
# today's events marked (`builder.start`, `interview.start`, `scout.start`, ...).
type SpanName = Literal[
    "lead",
    "small",
    "task",
    "builder",
    "interview",
    "scout",
    "investigation",
    "plan-talk",
    "polish",
    "checks",
    "review",
]


class Span(Frozen, frozen=True, kw_only=True):
    """One stretch of work for the time card: its name, the job (`task 2 of 5`, the repair of
    a failed check), who did it, when it began, and when it ended, if it did."""

    name: SpanName
    job: str | None = None
    by: str | None = None
    start: Moment
    end: Moment | None = None


class Plan(Frozen, frozen=True, kw_only=True):
    """The plan file and what its writing said: its tasks, a careful topic, a large plan."""

    path: str
    tasks: int | None = None
    careful: str | None = None
    large: bool = False


class Investigation(Frozen, frozen=True, kw_only=True):
    """A bug's or a question's investigation: its kind, its typed result and call, the line
    for the owner, where it looked, and whether it reproduced the bug."""

    kind: Literal["fix", "question"]
    found: Literal["bug", "none", "question", "unreproduced"] | None = None
    call: Literal["small", "full", "not-a-bug", "not-reproduced", "answer"] | None = (
        None
    )
    line: str | None = None
    where: str | None = None
    reproduced: bool | None = None
    report: TaskPath | None = None
    at: Moment | None = None


class Talk(Frozen, frozen=True, kw_only=True):
    """The plan talk's counts, which the pull request shows (`project.talk_form` on `main`)."""

    reviewer: str
    turns: int
    questions: int
    settled: int
    open: int
    repaired: int
    design: int
    unargued: int
    root: int
    layer: int
    shared: int
    at: Moment


type SeatError = Literal["missing", "login", "tokens", "usage-limit", "model"]
type StandInRole = Literal[
    "reviewer", "planner", "merger", "builder", "tester", "writer"
]


class FailedToo(Frozen, frozen=True, kw_only=True):
    """The stand-in's own start failed as well: the kind of error, and what its agent said
    (`stand_ins_of`, "then Codex gave an error too", on `main`)."""

    error: SeatError
    said: str | None = None


# The workers' seats: their stand-ins go into `Task.worker_stand_ins`, since Lem 0.4.27 reads
# a seat of `Task.stand_ins` as only the reviewer, the planner or the merge agent.
WORKER_SEATS = ("builder", "tester", "writer")


class StandIn(Frozen, frozen=True, kw_only=True):
    """A seat whose agent failed, and the fallback that stood in, until the owner's go on;
    `failed_too` when the fallback failed in turn."""

    seat: StandInRole
    failed: str
    error: SeatError
    said: str | None = None
    took: str | None = None
    at: Moment
    again: Moment | None = None
    failed_too: FailedToo | None = None


class FirstStandIn(StandIn, frozen=True, kw_only=True):
    """A stand-in of `Task.stand_ins`: its seat is only one of the first three, the one type of
    the release before, which refuses a record whose seat there is another."""

    seat: Literal["reviewer", "planner", "merger"]
