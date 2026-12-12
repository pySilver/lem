"""The feed's words of Lem's acts on a task's sessions: an open, a close, a wake, a wake the
terminal did not take, a turn the guard saw, its stop (`session.open`, `session.close`,
`session.wake`, `session.worked` and `session.stopped` of `main`'s `SAYS`), and a try of the plan
limit's wake line, whose words hold whether agterm took the send or refused it: agterm's refusal
is in the server's log."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.app.sessions.acts import Close, Missed, Open, Stopped, Tried, Wake
from lem.board.views.activity import stops
from lem.board.views.activity.told import LEM, QUIET, SPLIT, Told
from lem.model.owner.limit_record import EVERY_MINUTES
from lem.model.owner.stalled import QUIET_SECONDS

if TYPE_CHECKING:
    from lem.app.sessions.acts import Act
    from lem.app.sessions.guard_rule import Timeline

QUIET_MINUTES = QUIET_SECONDS // 60
CLOSED = MappingProxyType(
    {
        "handoff": "a fresh session took its place",
        "ended": "the task ended",
        "owner": "you closed it",
    }
)
OPENED = MappingProxyType(
    {
        "new": "for a new task",
        "handoff": "for the next phase",
        "update": "after an update of Lem, for the same phase",
        "dead": "in place of one that was gone",
        "merged": "after the merge, for the cleanup",
        "conflict": "to bring its pull request onto the base",
        "queue": "the task it waited for ended",
        "sync": "the base moved: the feature takes it in by a merge",
        "night": "for the night",
        "owner": "on your word",
        "stopped": (
            "beside the one that stopped, whose name in agterm now ends in “replaced”"
        ),
    }
)
WOKEN = MappingProxyType(
    {
        "merged": "the pull request is merged: the session cleans up",
        "conflict": (
            "GitHub calls the pull request conflicting: the session brings it onto the base"
        ),
        "queue": "the task it waited for ended",
        "sync": "the base moved: the feature takes it in by a merge",
    }
)
TRIED = Told(
    LEM,
    SPLIT,
    "Lem tried the plan limit’s wake line in the task’s session",
    (
        "the session waits for the plan limit: its next turn shows whether the limit "
        f"ended, and the board’s server tries again in {EVERY_MINUTES} minutes when it "
        "did not"
    ),
)
WORKED = Told(
    LEM,
    SPLIT,
    "Lem read the task’s session again, and it worked",
    (
        "a turn of the session came after the status message that Lem sent while it could "
        "not read it, so no stop waits for you"
    ),
)


def act(done: Act, line: Timeline) -> Told:
    """One act on the task's sessions in words."""
    match done:
        case Open():
            return opened(done)
        case Close():
            closed = CLOSED.get(done.why, done.why)
            return Told(QUIET, SPLIT, "A session of the task closed", closed)
        case Wake():
            return woken(done)
        case Stopped():
            return stops.stopped(done, line)
        case _:
            return quiet(done)


def quiet(done: Act) -> Told:
    """An act that is no open, close, wake or stop: a wake the terminal did not take, a try of
    the plan limit's wake line, or a turn the guard saw."""
    if isinstance(done, Missed):
        return missed(done)
    return TRIED if isinstance(done, Tried) else WORKED


def opened(done: Open) -> Told:
    """A session Lem opened: its name, its phase and why; a fresh one in a stopped one's place
    says that it took the task over."""
    phase = f"the {done.phase} phase" if done.phase else ""
    why = OPENED.get(done.why, done.why)
    sub = " · ".join(part for part in (phase, why) if part)
    if done.why == "stopped":
        return Told(LEM, SPLIT, "A fresh session took the task over", done.name, sub)
    return Told(LEM, SPLIT, "The task’s session opened", done.name, sub)


def missed(done: Missed) -> Told:
    """A wake for the owner's word that the terminal did not take, which the board's server
    sends again."""
    said = (
        f"agterm did not take the line ({done.said}); the board’s server sends it again"
    )
    head = "The wake for the owner’s word did not reach the task’s session"
    return Told(LEM, SPLIT, head, said)


def woken(done: Wake) -> Told:
    """A line Lem sent to the session: the guard's status message, the notice to an old session
    that a fresh one replaced it, or a wake with its reason."""
    if done.why == "status":
        return status(unread=done.unread)
    if done.why == "replaced":
        return Told(
            QUIET,
            SPLIT,
            "The board’s server told the old session that a fresh one replaced it",
            "it closes itself at the end of its turn",
        )
    said = WOKEN.get(done.why, done.why)
    return Told(LEM, SPLIT, "The board’s server woke the task’s session", said)


def status(*, unread: bool) -> Told:
    """The guard's status message, after a quiet it could read or one it could not."""
    if unread:
        quiet = (
            f"no event of the task for {QUIET_MINUTES} minutes, and Lem cannot read its "
            "session"
        )
    else:
        quiet = f"no sign of work for {QUIET_MINUTES} minutes"
    said = f"{quiet}: it says where the task stands and goes on with its next step"
    head = "The board’s server asked the task’s session for its status"
    return Told(LEM, SPLIT, head, said)
