"""A task: what was asked, its shape, its status and hold, its work, its criteria, its
decisions, its questions and its asks."""

from typing import Literal

from lem.records.again import HeardPick
from lem.records.asks import Ask
from lem.records.base import Day, Frozen, Moment, Slug
from lem.records.criteria import Criteria
from lem.records.decisions import Decision
from lem.records.holds import Hold
from lem.records.questions import Question
from lem.records.tickets import Ticket
from lem.records.work import FirstStandIn, Investigation, Plan, Span, StandIn, Talk

type Status = Literal[
    "queued",
    "shaping",
    "building",
    "planned",
    "ready",
    "landing",
    "open",
    "landed",
    "answered",
    "dropped",
]
type TaskType = Literal[
    "feat", "fix", "docs", "refactor", "perf", "test", "chore", "question"
]
type Track = Literal["small", "full"]
# What the shape hands on to: the interview, the fast track, the lead, an investigation.
type Then = Literal["interview", "fast", "lead", "investigation"]


class Shape(Frozen, frozen=True, kw_only=True):
    """The shape `task read` gave: the type and why, the track, the careful topics, what comes
    next, whether the words fit one open task, whether someone else asked, and the first line
    the session said of the task."""

    type: TaskType
    why: str
    track: Track
    careful: tuple[str, ...] = ()
    then: Then | None = None
    fits: bool = False
    someone_else: bool = False
    first_line: str | None = None


class Task(Frozen, frozen=True, kw_only=True):
    """`ask` keeps the owner's words once; `backlog_item` is the item its branch removes; `after`
    and `order` wait for every task he named; `part_of` is the feature it starts from and lands
    on. `mode` is his word on it; only the open sets `autonomous`, beside `alone` for Lem 0.4.26.
    `plan_only` stops it after its plan. `owner_careful` and `owner_review` are when he made it
    careful to its merge and the merge his. Old `heard` ids count no reply twice.
    """

    slug: Slug
    ask: str
    opened: Moment
    status: Status
    since: Moment
    hold: Hold | None = None
    branch: str | None = None
    backlog_item: str | None = None
    resumed_from: Slug | None = None
    ticket: Ticket | None = None
    night: Day | None = None
    plan_only: bool = False
    # Written by "go alone, plan only" up to 0.4.27, read by no code now; 0.4.29 or later may
    # drop it.
    plan_only_word: bool = False
    after: tuple[Slug, ...] = ()
    order: str | None = None
    part_of: Slug | None = None
    mode: Literal["with-owner", "alone"] = "with-owner"
    mode_since: Moment | None = None
    autonomous: bool = False
    shape: Shape | None = None
    owner_careful: Moment | None = None
    owner_review: Moment | None = None
    lead: Literal["builder", "session", "small"] | None = None
    plan: Plan | None = None
    investigation: Investigation | None = None
    talk: Talk | None = None
    spans: tuple[Span, ...] = ()
    stand_ins: tuple[FirstStandIn, ...] = ()
    # A worker's seat that failed (`work.WORKER_SEATS`), beside `stand_ins`, whose seat Lem
    # 0.4.27 reads as only the reviewer, the planner or the merge agent.
    worker_stand_ins: tuple[StandIn, ...] = ()
    criteria: Criteria = Criteria()
    decisions: tuple[Decision, ...] = ()
    questions: tuple[Question, ...] = ()
    asks: tuple[Ask, ...] = ()
    # Written up to Lem 0.4.27 only, read by the reply search; 0.4.29 or later may drop it.
    heard: tuple[str, ...] = ()
    # Each reply to a start again's question that `lem ask show` listed, with its session, which
    # the board server wakes no more for it; his other words no session hears again. The release
    # before drops it.
    again_heard: tuple[HeardPick, ...] = ()

    @property
    def every_stand_in(self) -> tuple[StandIn, ...]:
        """The stand-ins of the task's every seat: the reviewer's, the planner's and the merge
        agent's, then the workers'."""
        return (*self.stand_ins, *self.worker_stand_ins)
