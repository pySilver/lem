"""The head of a task's large card, what it does now in words (`board_model.now_head` on
`main`): a stop two releases back, a park or a block first, then the owner's hold or a
breaker (`held_head.py`), then the task's status, its landing's step (`landing_head.py`) and
its merge."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.views import merge_state, rule, telling
from lem.board.views.panel import held_head, landing_head
from lem.board.views.panel.leads import lead_of
from lem.model.landing import careful_words, review_stop, waits_for
from lem.model.owner import merging
from lem.records.holds import Blocked, Parked, ReleaseHold
from lem.store import release_wait

if TYPE_CHECKING:
    from lem.board.views.world import Seen
    from lem.records.record import Record

OLDER_RELEASE = "It began on an older release of Lem"
# The head of each status that says it alone.
PLAIN = MappingProxyType(
    {
        "shaping": "Its session opened: it reads the request",
        "ready": "Waits for its checks",
        "landed": "Landed",
        "dropped": "Dropped",
        "answered": "Answered: it ended with a report and nothing to merge",
    }
)
# The head of an open pull request by who its merge waits for.
PROPOSED = MappingProxyType(
    {
        "reads": "Proposed: the merge agent reads it",
        "merges": "Proposed: the merge agent found nothing for you, and Lem merges it",
        "relands": "Proposed: Lem lands it again",
    }
)
GAP = "Proposed: a builder closes the gap the merge agent named, and Lem lands it again"
# The owner's repair at the merge waits for his words or its builder.
REPAIR = (
    "Proposed: a builder makes your repair, then one review round reads it, and Lem proposes "
    "it again"
)
REPAIR_ASKS = (
    "Proposed: your repair waits for what it should change, in the task's thread; "
    "nothing merges meanwhile"
)


def now_head(seen: Seen, after: tuple[str, ...] = ()) -> str:
    """What the task of `seen` does now; `after` names the dropped task it was queued
    behind."""
    task = seen.record.task
    hold = task.hold
    if task.status in rule.ENDED or hold is None:
        return status_head(seen, after)
    if isinstance(hold, ReleaseHold):
        return OLDER_RELEASE
    if isinstance(hold, Parked):
        return "Parked: nobody works on it until you bring it back"
    if isinstance(hold, Blocked):
        return blocked(hold)
    return held_head.held(seen)


def blocked(hold: Blocked) -> str:
    """A block: the base a task of its own repairs, the review's stop that waits for the
    owner's answer, a hold that waits for a release of Lem or for his step
    (`model/landing/waits_for.py`), or a session that stopped."""
    if hold.after is not None:
        return "It waits for the base: a task of its own repairs the check that fails there"
    if hold.why.startswith(review_stop.STOPPED):
        return (
            "The review stopped it after rounds that kept leaving a must-fix: it waits for "
            "your answer"
        )
    version = release_wait.waited(hold)
    if version is not None:
        return f"It waits for a release of Lem after {version}"
    if hold.why.startswith(f"{waits_for.STEP} "):
        return "It waits for your step"
    return "Its session stopped: it waits for your word"


def status_head(seen: Seen, after: tuple[str, ...]) -> str:
    """The head of a task no hold holds, by its status."""
    record = seen.record
    task = record.task
    if task.status == "queued":
        return queued(record, after)
    if task.status == "building":
        return building(record)
    if task.status == "planned":
        return planned(record)
    if task.status in {"landing", "open"}:
        said = telling.waiting(record) or merge_state.said(record)
        return said or repairing(seen) or moving(seen)
    return PLAIN.get(task.status, f"Status “{task.status}”")


def planned(record: Record) -> str:
    """A plan no hold of the owner holds: its plan talk, or the agent after it."""
    if record.task.talk is not None:
        return "The plan talk is done: the plan waits for the agent that builds it"
    return "The plan waits for its plan talk"


def queued(record: Record, after: tuple[str, ...]) -> str:
    """A queued task: the dropped task it waited for, the turn the server gave it, or its
    start. The large card takes the header's words in place of this head while the task waits
    for another task or its turn (`waiting.queued_words`), so a task with dependencies and no
    dropped one comes here only once the server gave it its turn."""
    if after:
        names = " and ".join(after)
        verb = "was" if len(after) == 1 else "were"
        return f"{names} {verb} dropped: your word starts or ends this task"
    return "Lem gave this task its turn" if record.task.after else "Waits to start"


def building(record: Record) -> str:
    """A task that builds: its investigator, or who works on it."""
    if rule.investigates(record.task):
        return "Its investigator examines it, before any criterion"
    lead = lead_of(record)
    return lead.head if lead else "An agent plans and builds it"


def repairing(seen: Seen) -> str | None:
    """The owner's repair at the merge call of the proposed tip while it runs
    (`merging.repairing`): a builder makes it, or it waits for his words of what to repair;
    None otherwise."""
    repair = merging.repairing(seen.merge_look())
    if repair is None:
        return None
    return REPAIR_ASKS if repair.what is None else REPAIR


def moving(seen: Seen) -> str:
    """A landing's step, or the merge an open pull request waits for."""
    record = seen.record
    if record.task.status == "landing":
        return landing_head.landing(record)
    look = seen.merge_look()
    wait = merging.merge_wait(look) or ""
    if wait == "relands" and careful_words.after_proposal(record):
        return "Proposed: the owner called it careful. Lem starts a new round."
    if wait == "relands" and merging.gap_of_session(look):
        return GAP
    if wait == merging.FRONT:
        holder = seen.basis.front
        return (
            f"Proposed: your approval stands. It waits behind {holder}, whose run holds the "
            "front of the merge line, and Lem lands it after that task"
        )
    return PROPOSED.get(wait, "Proposed: it waits for your merge")
