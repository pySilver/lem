"""The numbers of a task's progress card (`board_task.progress` on `main`): who works on it, its
last commit, how long it is open, its checks, its newest review, and its decisions."""

from types import MappingProxyType
from typing import TYPE_CHECKING

from lem.board.inputs import clock
from lem.board.inputs.names import plural
from lem.board.inputs.task.now import Stat
from lem.board.views import rounds
from lem.board.views.panel.common import closed, stamp
from lem.board.views.panel.decided import decisions
from lem.board.views.panel.leads import lead_of
from lem.model.landing import checks_result
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.board.inputs.text import Look
    from lem.board.views.world import Seen, World
    from lem.records.landing.review import Reviewed
    from lem.records.record import Record

NONE = "–"
REPORT = "none: it ended with a report"
CHECKS = "Checks"
# The value and the look of the Checks stat, by the result of the newest run.
CHECK_LOOKS: Mapping[str, tuple[str, Look]] = MappingProxyType(
    {
        "passed": ("green", "ok"),
        "red": ("red", "bad"),
        "refused": ("refused", "bad"),
        "stopped": ("stopped", "lem"),
    }
)


def stats(world: World, seen: Seen) -> tuple[Stat, ...]:
    """The six numbers of the task of `seen`."""
    record = seen.record
    worked = (who(record), commit(seen), open_for(world, record))
    return (*worked, checks(record), review(record), decisions(record))


def who(record: Record) -> Stat:
    """Who works on it: its lead, its investigator, or nobody yet."""
    lead = lead_of(record)
    task = record.task
    if lead is not None:
        shown, said = lead.tag, lead.stat
    elif task.investigation is not None:
        shown, said = (
            "investigator",
            "an investigator examined the bug or the question first",
        )
    else:
        shown = NONE
        said = "no agent was started" if closed(task) else "no agent was started yet"
    return Stat(label="Who works on it", shown=shown, said=said)


def commit(seen: Seen) -> Stat:
    """The newest commit of its branch."""
    head = seen.head
    if head is not None:
        return Stat(label="Last commit", shown=head.sha[:7], said=head.subject)
    task = seen.record.task
    said = (
        "no commit of its branch is on record"
        if closed(task)
        else "no commit on its branch yet"
    )
    return Stat(label="Last commit", shown=NONE, said=said)


def open_for(world: World, record: Record) -> Stat:
    """How long it is open, or was."""
    task = record.task
    said = f"opened {stamp(world, task.opened)}"
    if closed(task):
        length = clock.length((task.since - task.opened).total_seconds())
        return Stat(label="Open for", shown=length, said=said)
    when = clock.since(task.opened, world.clock.now)
    return Stat(label="Open for", shown=when.shown, when=when, said=said)


def checks(record: Record) -> Stat:
    """The newest run of its checks by its result (`checks_result.of`): green, red, refused with
    its reason, or stopped, and how many commands ran."""
    found = checks_result.of(record)
    if found is None:
        answered = record.task.status == "answered"
        said = REPORT if answered else "they run before the pull request"
        return Stat(label=CHECKS, shown=NONE, said=said)
    shown, look = CHECK_LOOKS[found.outcome]
    return Stat(label=CHECKS, shown=shown, said=under_checks(found), look=look)


def under_checks(run: checks_result.RunResult) -> str:
    """What the Checks stat says under its value: a refused run's reason, a stop before the
    first command, or how many commands ran."""
    if run.reason:
        return run.reason
    if run.outcome == "stopped" and not run.commands:
        return "stopped before the first command"
    return f"{plural(len(run.commands), 'command')} in the last run"


def review(record: Record) -> Stat:
    """Its newest review: its verdict, its round and its kind."""
    landing = record.landing or Landing()
    if not landing.reviews:
        answered = record.task.status == "answered"
        said = REPORT if answered else "after the checks, before the proposal"
        return Stat(label="Review", shown=NONE, said=said)
    newest = landing.reviews[-1]
    verdict = rounds.verdict(newest)
    return Stat(
        label="Review",
        shown=verdict,
        said=round_of(newest, landing),
        look="ok" if verdict == "clean" else "bad",
    )


def round_of(newest: Reviewed, landing: Landing) -> str:
    """`round 2, a round with the profiles that fit`, the round by its place across the task
    (`rounds.named`)."""
    kind = rounds.KIND[newest.kind]
    return f"{rounds.named(newest, landing)}, {kind}"
