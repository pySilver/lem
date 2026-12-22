"""The marks of a task that its card and its header share (`board_pages.card_chips` on `main`):
a session it lacks or that stopped, a session that waits for the plan limit, checks whose newest
run was red or refused the change, a review that left a must-fix before any proposal, and green or
not green.

The wait for the plan limit is Lem's, not the owner's: its chip says it in the board's clock time
with the look of Lem's acts, never `bad`, and no row of Waits for you stands beside it. The card's
chip says only what comes next: "wake unread" while the wake line of the wait waits unread in the
session's mailbox, else the next try, else that it waits. The header's chip, and the hover of
both, say the whole line: since when, then the session that holds the wake line unread in place
of the next try, which sends no line then; and the hover says to look at that session in agterm."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs import clock
from lem.board.inputs.parts import Chip
from lem.board.views import rounds
from lem.board.views.glance import short, word_of
from lem.model.landing import checks_result, green, green_shown, review_owed
from lem.model.owner.limit_record import EVERY_MINUTES
from lem.model.owner.stalled import QUIET_SECONDS

if TYPE_CHECKING:
    from lem.board.views.world import Clock
    from lem.model.owner.looks import Row, Session
    from lem.records.landing.record import Landing
    from lem.records.record import Record

# What green means, in the words of the first line of a green pull request.
GREEN = green.MEANS
ALERT = "triangle-exclamation"
# The results of a run of the checks that are not a pass and not a stop, which the mark of red
# checks shows.
NOT_PASSED = frozenset(("red", "refused"))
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

# The words of the wait, which start its whole line and are the card's chip before a next try.
WAITS = "waits for the plan limit"
# The card's chip while the wake line waits unread in the session's mailbox.
WAKE_UNREAD = "wake unread"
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
    """The header's chip of the wait of the task's session for the plan limit: its whole line in
    the board's clock time at `at`, since when, then the next try or in its place the session
    whose mailbox holds the wake line unread; None when it does not wait. The hover repeats the
    line before what the wait is."""
    if session is None:
        return None
    line = wait_line(session, at)
    return None if line is None else limit_chip(line, line, session)


def next_step(session: Session | None, at: Clock) -> Chip | None:
    """The card's chip of the wait for the plan limit: only what comes next, "wake unread", the
    next try, or that it waits, so that a narrow card holds it; None when it does not wait. Its
    hover keeps the whole line, with the session's name, before what the wait is."""
    if session is None:
        return None
    line = wait_line(session, at)
    return None if line is None else limit_chip(step_of(session, at), line, session)


def wait_line(session: Session, at: Clock) -> str | None:
    """`waits for the plan limit since 15:10`, then `, wake unread in session NAME` or `, next
    try 15:25`; None when the session does not wait."""
    if session.waits is None:
        return None
    since = clock.stamp(session.waits, at.now, at.zone)
    line = f"{WAITS} since {since}"
    if session.wake_unread_in is not None:
        return f"{line}, wake unread in session {session.wake_unread_in}"
    if session.next_try is not None:
        return f"{line}, {step_of(session, at)}"
    return line


def step_of(session: Session, at: Clock) -> str:
    """What comes next in the wait: `wake unread`, `next try 15:25`, or that it waits."""
    if session.wake_unread_in is not None:
        return WAKE_UNREAD
    if session.next_try is None:
        return WAITS
    tried = clock.stamp(session.next_try, at.now, at.zone)
    return f"next try {tried}"


def limit_chip(label: str, line: str, session: Session) -> Chip:
    """The chip of the wait: `label` on it, and in its hover the whole `line`, then what the wait
    is and, while the wake line waits unread, where it waits."""
    unread_in = session.wake_unread_in
    hover = LIMIT if unread_in is None else unread_hover(unread_in)
    title = f"{line}\n{hover}"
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
    """Checks that did not pass, by the result of the newest run (`checks_result.of`): how many
    of its commands failed, or that it refused the change, with its reason in the hover; None
    for a run that passed or was stopped, or no run."""
    found = checks_result.of(record)
    if found is None or found.outcome not in NOT_PASSED:
        return None
    label = red_label(found)
    return Chip(label=label, icon=ALERT, look=BAD, title=hover(found))


def red_label(run: checks_result.RunResult) -> str:
    """`checks refused`, `checks red: 1 of 2`, or `checks red` for a run with no command."""
    if run.outcome == "refused":
        return "checks refused"
    count = len(run.commands)
    if not count:
        return "checks red"
    failed = len(run.failed)
    return f"checks red: {failed} of {count}"


def hover(run: checks_result.RunResult) -> str:
    """The run's result on its tip, its reason when it refused, then each command, with no
    last line: one can be thousands of characters long."""
    head = checks_result.HEADS[run.outcome]
    if run.tip:
        head = f"{head} on {short(run.tip)}"
    reason = (run.reason,) if run.reason else ()
    return "\n".join((head, *reason, *map(command_line, run.commands)))


def command_line(ran: checks_result.Ran) -> str:
    """`passed  make test`, `exit 1  make test`, or `failed  make test` for a command whose
    exit the end of the release before did not keep."""
    return f"{word_of(ran)}  {ran.command}"


def review(record: Record) -> Chip | None:
    """A review that left a must-fix, while no proposal is on record."""
    landing = record.landing
    if landing is None or not landing.reviews or landing.proposed is not None:
        return None
    newest = landing.reviews[-1]
    must = rounds.counts(newest)[0]
    if not must:
        return None
    title = "\n".join(rounds.line(one, landing) for one in landing.reviews)
    return Chip(label=f"{must} must-fix", icon="eye", look=BAD, title=title)


def verdict(record: Record) -> Chip | None:
    """Green or not green, with what green means or the reasons; not green with its reason
    while its own commits owe the short read of changed output (`review_owed.seen`)."""
    landing: Landing | None = record.landing
    proposed = landing.proposed if landing else None
    if proposed is None:
        return None
    if review_owed.seen(record):
        return Chip(label="not green", icon=ALERT, look="you", title=review_owed.REASON)
    if proposed.green:
        return Chip(label="green", icon="check", look="ok", title=GREEN)
    title = "\n".join(green_shown.shown(record, proposed.reasons))
    return Chip(label="not green", icon=ALERT, look="you", title=title)
