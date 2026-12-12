"""The wait the checks write into the journal and the wait their status gives: a wait at the
gate, and a wait of the running checks for the serial lock with its end (`checks_lend.py`)."""

from datetime import UTC, datetime
from functools import partial
from itertools import takewhile
from typing import TYPE_CHECKING, Literal

from lem.app.landing import changes
from lem.model.landing import checks_said
from lem.records.base import Frozen, Moment
from lem.records.journal.landing import CheckEnd, CheckWait
from lem.records.journal.task import SpanMark
from lem.store import tasks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.journal.entry import Entry


class Waited(Frozen, frozen=True, kw_only=True):
    """What `--status` gives about the wait: its moment, its facts and the owner's line."""

    at: Moment
    wait: checks_said.Wait
    say: str


def noted(state: Path, slug: str, entry: CheckWait) -> None:
    """Write one wait into the task's journal."""
    record = tasks.read(state, slug)
    tasks.update(state, slug, partial(changes.noted, entry=entry), record.revision)


def wait_of(
    wait: checks_said.Wait, slug: str, position: int, now: float, *, run: str | None
) -> CheckWait:
    """The facts and words of one wait, tied to the run that wrote it, in the form of the release
    before (`CheckWait`): a wait behind another run has the reason "behind", and a wait for a
    place the reason "load", with the load now and the start number 0, which that release reads
    as a wait for a free place. The load decides nothing; the record keeps it."""
    return CheckWait(
        at=datetime.fromtimestamp(now, UTC).replace(microsecond=0),
        reason="behind" if wait.behind else "load",
        load=wait.load,
        start_below=0,
        behind=wait.behind,
        position=position,
        behind_repo=wait.behind_repo,
        why=wait.why,
        unread=wait.unread,
        say=checks_said.waiting(slug, wait),
        run=run,
        places=wait.places,
        held=wait.held,
    )


def serial_of(
    slug: str,
    edge: Literal["wait", "end"],
    now: float,
    load: float,
    run: str | None,
) -> CheckWait:
    """The wait of the running checks for the serial lock (`edge` "wait"), or its end, tied to
    the run; with the load now, the start number 0 and the reason "load", the form the release
    before reads."""
    said = checks_said.SERIAL[edge]
    return CheckWait(
        at=datetime.fromtimestamp(now, UTC).replace(microsecond=0),
        reason="load",
        load=load,
        start_below=0,
        say=f"{slug}: {said}",
        run=run,
        serial=edge,
    )


def shown(entry: CheckWait) -> Waited | None:
    """The status shape of a journal wait with all its facts, a wait of the release before too:
    one for the load or for a landing's turn to start keeps the words it was written with."""
    if entry.load is None or entry.start_below is None or entry.say is None:
        return None
    wait = checks_said.Wait(
        load=entry.load,
        places=entry.places,
        held=entry.held,
        behind=entry.behind,
        behind_repo=entry.behind_repo,
        why=entry.why,
        unread=entry.unread,
        after=entry.after,
        starts_in=entry.starts_in,
    )
    return Waited(at=entry.at, wait=wait, say=entry.say)


def latest(journal: tuple[Entry, ...], run: str | None) -> Waited | None:
    """The active run's latest wait, until the checks start or end, or the end of its wait for
    the serial lock."""
    if run is None:
        return None
    active = takewhile(before_checks, reversed(journal))
    entry = next(
        (one for one in active if isinstance(one, CheckWait) and one.run == run),
        None,
    )
    if not isinstance(entry, CheckWait) or entry.serial == "end":
        return None
    return shown(entry)


def before_checks(entry: Entry) -> bool:
    """Whether this entry leaves a wait for the active run in force."""
    if isinstance(entry, SpanMark):
        return entry.name != "checks"
    return not isinstance(entry, CheckEnd)
