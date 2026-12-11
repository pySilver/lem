"""Poll the Inbox beside the board's other duties, at its own interval."""

import logging
from typing import TYPE_CHECKING

from lem.addons.inbox import busy_retry, week, words, workspace
from lem.kernel import clock
from lem.kernel.errors import Fault, Refusal
from lem.records.base import Frozen
from lem.store.places import Workspace

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.records.base import Moment


type Targets = Callable[[], tuple[Target, ...]]
type Report = Callable[[str, str | None], None]
# The problem line of each workspace, None for one with none.
type Problems = tuple[str | None, ...]

# The Inbox poll interval on main, 2026-11-25.
INTERVAL = 10
# The errors of a look that are its problem line only: any other is a defect of Lem, whose
# traceback the server's log keeps (`cycle`).
EXPECTED = (Fault, Refusal, OSError)
LOGGER = logging.getLogger(__name__)


class Target(Frozen, frozen=True, kw_only=True):
    """A real workspace and its address on the board's tailnet door, None while the door is
    closed: the board's own address is the Mac's, which the owner's phone cannot open; and the
    machine's name in the board's addresses (`Facts.host`), which the weekly digest's subject
    names."""

    where: Workspace
    url: str | None
    host: str
    name: str | None = None


def cycle(targets: Targets, report: Report) -> None:
    """One failure does not keep another workspace from its Inbox. The owner's words of every
    workspace are taken first, before the look of any (`words.py`), so of the "busy" and "back"
    he said in all of them only the newest runs. After the look of every workspace, a "busy" in
    force is tried again (`busy_retry.py`). The look's moment is the kernel's clock, and the
    weekly digest reads it in the machine's local time.

    Last, the first error of a look that is not `EXPECTED` goes up unchanged, after it was its
    workspace's line: the server's loop (`board/turns.py`, `kept_up`) logs its traceback."""
    try:
        listed = targets()
    except (Fault, Refusal, OSError) as error:
        report("*", str(error))
        return
    report("*", None)
    unexpected: list[Exception] = []
    busy_retry.passed(listed, looked_at(listed, report, unexpected), report)
    if unexpected:
        raise unexpected[0]


def looked_at(
    listed: tuple[Target, ...], report: Report, unexpected: list[Exception]
) -> Problems:
    """Look at each workspace of `listed`, at one moment of the clock: the line reported for
    each, by their order."""
    now = clock.now()
    return tuple(
        reported(report, target, now, said, unexpected)
        for target, said in zip(listed, heard_of(listed, now), strict=True)
    )


def reported(
    report: Report,
    target: Target,
    now: Moment,
    said: str | None,
    unexpected: list[Exception],
) -> str | None:
    """Look at one workspace, and report its problem beside the line `said` of the owner's
    words in it: the line reported, which the try again of "busy" keeps beside its own."""
    line = workspace.joined_line(problem_of(target, now, unexpected), said)
    report(target.name or target.where.checkout.name, line)
    return line


def heard_of(listed: tuple[Target, ...], now: Moment) -> Problems:
    """The problem line of the owner's words in each workspace of `listed`, by their order: a
    fault of the whole step is the line of each."""
    try:
        return words.steps(tuple(target.where for target in listed), now)
    except (Fault, Refusal, OSError) as error:
        return tuple(str(error) for _ in listed)


def problem_of(target: Target, now: Moment, unexpected: list[Exception]) -> str | None:
    """The look's problem at one workspace, or None when it had none. Any failure of the look
    is that workspace's problem line, so that the next workspace is still looked at, as the
    duties' runner keeps each duty's failure apart (`board/duties/seams.py`, `attempt`); one
    that is not `EXPECTED` goes into `unexpected` too, for `cycle` to raise."""
    local = week.Local(host=target.host, at=now.astimezone())
    try:
        saved = workspace.tick(target.where, now, target.url, local=local)
    except Exception as error:
        # At debug level, which the server's log does not show: an error that is not
        # `EXPECTED` reaches that log through `cycle`, as `seams.traced` does for a duty's.
        LOGGER.debug("One workspace's look at the Inbox failed", exc_info=True)
        if not isinstance(error, EXPECTED):
            unexpected.append(error)
        return said_of(error)
    return saved.problem


def said_of(error: Exception) -> str:
    """The failure's kind and words on one line, a refusal's fix after its why, as the
    duties' runner words a failure (`board/duties/seams.py`, which an add-on does not import):
    never empty, also for an error with no words."""
    why = str(error)
    if isinstance(error, Refusal):
        why = f"{why}. {error.fix}"
    said = " ".join(why.split())
    return f"{type(error).__name__}: {said}"
