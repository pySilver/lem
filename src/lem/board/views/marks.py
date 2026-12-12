"""The marks of a task that its card and its header share (`board_pages.card_chips` on `main`):
a session it lacks or that stopped, a session that waits for the plan limit, red checks, a review
that left a must-fix before any proposal, and green or not green.

The wait for the plan limit is Lem's, not the owner's: its chip says it in the board's clock time
with the look of Lem's acts, never `bad`, and no row of Waits for you stands beside it. While the
wake line of the wait waits unread in the session's mailbox, the chip names the session in place
of the next try, which sends no line then, and its hover says to look at that session in agterm."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs import clock
from lem.board.inputs.parts import Chip
from lem.board.views import rounds
from lem.model.landing import green
from lem.model.owner.limit_record import EVERY_MINUTES
from lem.model.owner.stalled import QUIET_SECONDS

if TYPE_CHECKING:
    from lem.board.views.world import Clock
    from lem.model.owner.looks import Row, Session
    from lem.records.landing.checks import Outcome
    from lem.records.landing.record import Landing
    from lem.records.record import Record

# What green means, in the words of the first line of a green pull request.
GREEN = green.MEANS
ALERT = "triangle-exclamation"
BAD = "bad"
# The guard's minutes with no sign of work before a due step that did not start shows.
QUIET = QUIET_SECONDS // 60
# A session the task lacks, or that stopped, as its chip says it, and the chip's hover.
SESSIONS = MappingProxyType(
    {
        "deaf": (
            "session does not answer",
            "A wake-up has waited in the task’s session for 10 minutes or more",
        ),
        "stopped": (
            "session stopped",
            "The task’s session stopped: open a session from its page to start a fresh one",
        ),
        "unread": (
            "no work seen",
            (
                "Lem sees no work of the task, and cannot read its session: look at the "
                "session in agterm; when it is gone or does no work, open a session from its "
                "page to start a fresh one"
            ),
        ),
        "stalled": (
            "step not started",
            (
                "A step of the task is due, and its session showed no sign of work for "
                f"{QUIET} minutes: look at the session from its page, and tell "
                "it to go on"
            ),
        ),
        "gone": (
            "no session",
            "No agent runs the task now: open a session from its page to start a fresh one",
        ),
    }
)

# The hover of the chip of a session that waits for the plan limit.
LIMIT = (
    "The task’s session stopped on the plan’s usage limit and waits in its own pane. Every "
    f"{EVERY_MINUTES} minutes, or as soon as a model replies again, Lem sends a waiting pane "
    "one wake line as mail; until a try works, Lem opens no session by itself"
)
# What the hover adds while the wake line waits unread in the session's mailbox.
UNREAD = (
    "The wake line waits unread in the mailbox of the session {name}, and Lem sends it no "
    "second one: look at that session in agterm"
)


def session(rows: tuple[Row, ...]) -> Chip | None:
    """A session the task lacks or that stopped, as its row in Waits for you says."""
    need = need_of(rows)
    if need is None:
        return None
    label, title = SESSIONS[need]
    return Chip(label=label, icon=ALERT, look=BAD, title=title)


def limit(session: Session | None, at: Clock) -> Chip | None:
    """The wait of the task's session for the plan limit: since when, and the next try, in the
    board's clock time at `at`, or in place of the next try the session whose mailbox holds the
    wake line unread; None when it does not wait. The hover repeats the words, which a narrow
    card cuts, before what the wait is."""
    if session is None or session.waits is None:
        return None
    since = clock.stamp(session.waits, at.now, at.zone)
    label = f"waits for the plan limit since {since}"
    hover = LIMIT
    if session.wake_unread_in is not None:
        label = f"{label}, wake unread in session {session.wake_unread_in}"
        hover = unread_hover(session.wake_unread_in)
    elif session.next_try is not None:
        tried = clock.stamp(session.next_try, at.now, at.zone)
        label = f"{label}, next try {tried}"
    title = f"{label}\n{hover}"
    return Chip(label=label, icon="clock", look="lem", title=title)


def unread_hover(name: str) -> str:
    """The hover of the wait while its wake line waits unread in the mailbox of the session
    `name`: what the wait is, then where the line waits."""
    unread = UNREAD.format(name=name)
    return f"{LIMIT}\n{unread}"


def need_of(rows: tuple[Row, ...]) -> str | None:
    """What the task lacks of its session: `stopped`, `unread` (a stop of a session Lem
    cannot read, which may still work), `stalled` (a due step its session did not start, and
    no stop), `deaf`, `gone`, or None."""
    for row in rows:
        if row.kind == "stopped":
            return stop_of(row)
        if row.kind == "session":
            return "deaf" if row.deaf else "gone"
    return None


def stop_of(row: Row) -> str:
    """Which row of the kind `stopped` `row` is: a due step that did not start, a stop Lem
    could not read, or a confirmed stop."""
    if row.stalled:
        return "stalled"
    return "unread" if row.unread else "stopped"


def checks(record: Record) -> Chip | None:
    """Red checks: how many of the last run's commands did not pass."""
    checked = record.landing.checked if record.landing else None
    outcomes = checked.outcomes if checked else ()
    bad = [one for one in outcomes if not one.passed]
    if not bad:
        return None
    title = "\n".join(command_line(one) for one in outcomes)
    label = f"checks red: {len(bad)} of {len(outcomes)}"
    return Chip(label=label, icon=ALERT, look=BAD, title=title)


def command_line(outcome: Outcome) -> str:
    """`green  make test  212 passed`, or `exit 1  ...`."""
    word = "green" if outcome.passed else f"exit {outcome.exit}"
    last = outcome.last or ""
    return f"{word}  {outcome.command}  {last}"


def review(record: Record) -> Chip | None:
    """A review that left a must-fix, while no proposal is on record."""
    landing = record.landing
    if landing is None or not landing.reviews or landing.proposed is not None:
        return None
    newest = landing.reviews[-1]
    must = rounds.counts(newest)[0]
    if not must:
        return None
    title = "\n".join(rounds.line(one) for one in landing.reviews)
    return Chip(label=f"{must} must-fix", icon="eye", look=BAD, title=title)


def verdict(record: Record) -> Chip | None:
    """Green or not green, with what green means or the reasons."""
    landing: Landing | None = record.landing
    proposed = landing.proposed if landing else None
    if proposed is None:
        return None
    if proposed.green:
        return Chip(label="green", icon="check", look="ok", title=GREEN)
    title = "\n".join(proposed.reasons)
    return Chip(label="not green", icon=ALERT, look="you", title=title)
