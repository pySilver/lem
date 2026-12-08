"""The send of one run of the scan to the owner's Inbox, for `lem scan tell` (`telling.py`): its
told file, written first when every proposal of the run has a verdict, or sent again as it is
when its receipt is not there; or why the run waits, or why the Inbox did not take it."""

from typing import TYPE_CHECKING

import msgspec

from lem.addons.scan import told
from lem.app.asks import inbox as inboxes
from lem.kernel.errors import Refusal
from lem.records.base import Frozen, Moment

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.plannotator import Inbox
    from lem.records.scan_runs import Run

# The verdicts that leave a proposal with none yet. A proposal whose checkout does not read
# (`unread`: its folder is gone, or its records do not read) waits for no reviewer, as the stage
# starts none for it: its run goes with why.
UNDECIDED = frozenset(("waiting",))


class SentRun(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A run whose told file the Inbox took: the run, the file, the thread's link, and whether
    the Inbox gave back a message it took before."""

    run: Moment
    path: str = msgspec.field(name="file")
    url: str
    replayed: bool


class HeldRun(Frozen, frozen=True, kw_only=True):
    """A run that sends nothing yet, and why."""

    run: Moment
    why: str


type Outcome = SentRun | HeldRun | str


def sent_one(folder: Path, bind: Callable[[], Inbox], run: Run, now: Moment) -> SentRun:
    """Send the told file of `run` through the Inbox `bind` gives, refused when it does not
    run; then write its receipt."""
    inbox = bind()
    inboxes.running(inbox)
    path = told.written(folder, run)
    message = told.message_of(run, path)
    sent = inbox.send(message)
    told.receipt_written(run, path, message, sent, now)
    return SentRun(
        run=run.at, path=path.as_posix(), url=sent.url, replayed=sent.replayed
    )


def outcome_of(
    folder: Path, bind: Callable[[], Inbox], run: Run, now: Moment
) -> Outcome:
    """Send the run's told file, or say why it waits, or why the Inbox did not take it."""
    waiting = [one.proposal for one in run.verdicts if one.verdict in UNDECIDED]
    path = told.path_of(folder, run)
    if waiting and not path.is_file():
        named = ", ".join(waiting)
        return HeldRun(run=run.at, why=f"no verdict yet on {named}")
    try:
        return sent_one(folder, bind, run, now)
    except Refusal as refusal:
        return f"{path.name} ({refusal.why})"
