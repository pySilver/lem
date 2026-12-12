"""A task: what was asked, its shape, its status and hold, its work, its criteria, its
decisions, its questions and its asks (the design's part 3)."""

from typing import Literal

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
    """One task. `ask` is the owner's words as given, the one place they are kept: his text,
    with a backlog item's path in it or not, or the item's path alone when the board's "Start a
    task" or the night opened it; `backlog_item` is the item whose work the task does, which its
    branch removes; `after` and `order` queue it behind other tasks, all of them, and by his
    words; `part_of` is the feature whose branch a part starts from and lands on; `mode` is the
    owner's own word on the task, `alone` from his "go alone" of Lem 0.4.26 or the open of a
    task that runs without him, `with-owner` from his "with me" of 0.4.26 or by default, with
    its moment in `mode_since` (none by default); `autonomous` that the task runs without him
    from its open, by the key `--auto` or a night's open, written at the open only and changed
    by nothing, with `mode` `alone` beside it so that Lem 0.4.26 reads the task as one that went
    alone; and `plan_only` that it stops after its plan, which "go alone, plan only" of 0.4.26
    set too, with `plan_only_word` when that word set it (a record with no `plan_only_word`
    holds a stop of the open), which this release reads by no code and clears with `plan_only`
    at the owner's build (`model/task/build_word.py`); `owner_careful` is when the owner
    said the task is careful until its merge (his "make it careful"); `owner_review` is when he last
    said that he reviews it before its merge (`/lem hold-merge`), which makes the merge his;
    `questions` hold the owner's answer to a hold of his (the criteria's wait, a plan, a
    breaker), and the cards of the release before, which stay readable and are no longer
    written; `asks` are the questions Lem put to the owner as Markdown in the task's Inbox
    thread (`records/asks.py`); `heard` are the ids of the owner's replies in the task's Inbox
    threads that Lem 0.4.26 took as his word ("go alone", "with me", "busy", "back"), which the
    reply search skips (`app/asks/inbox_heard.py`) and this release adds none to."""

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

    @property
    def every_stand_in(self) -> tuple[StandIn, ...]:
        """The stand-ins of the task's every seat: the reviewer's, the planner's and the merge
        agent's, then the workers'."""
        return (*self.stand_ins, *self.worker_stand_ins)
