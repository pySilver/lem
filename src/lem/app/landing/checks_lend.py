"""The lend of a place while a run waits for the repository's serial lock (`checks_serial.holding`,
the one wait that `lem serial` and the browser level of Lem's test entry take). Who may lend is
`checks_lender.py`; how the count reads a lend is `checks_lent.py`.

The wait finds the place it lends, its own or that of its nearest ancestor that holds one, and,
under the hold of `load.lock`, holds the file `lent/N.lock` in the folder of that place's count
for its wait, with the lend in it. A line of `places.log` says the lend (`act` "free", `lend`
"lend"), and a landing's journal says the wait (`serial` "wait"), which the board says as a wait
for the tests that run one at a time. The wait looks every `LOOK` seconds under the same hold.
When the count admits its return (`checks_lent.Count.admits`), it takes the lock with a try and
ends its lend at that one moment (`act` "take", `lend` "return"; the journal's `serial` "end").
With no place to lend, the wait blocks on the lock, as before.

The lend's `flock` goes with its process, so a stop or a kill of the wait ends the lend with no
take-back that waits, and the holder's place counts as held again, also while another run holds
the file it took: the machine counts one place over its count until a run ends, and no run
starts meanwhile, since a take counts again under the hold of `load.lock` (`checks_place.taken`).
Every stop that Lem makes reaches the holder first and ends the command's whole group with it
(`checks_group.py`: `lem land checks --stop`, the fence's time limit, a term of the agent's
shell), so the holder frees its place within the stop's grace, and the count is one over only for
those seconds; a kill of the waiting process alone, from outside Lem, keeps it one over until
the holder's command ends. The count may go over for that time, never under, and no level goes
unrun. A stop writes the return's line on its way out; a kill writes none, and the next line
counts the places held at its moment.
"""

import contextlib
import dataclasses
import fcntl
import os
from typing import TYPE_CHECKING, Literal, Self

import msgspec

from lem.app.landing import checks_gate, checks_lent, checks_place, checks_waits
from lem.kernel import clock, fence, folders, locks

if TYPE_CHECKING:
    from io import TextIOWrapper
    from pathlib import Path

    from lem.app.landing.checks_lender import Lender


@dataclasses.dataclass(kw_only=True, slots=True)
class Lend:
    """A place this process lends while it waits: Lem's home, the folder of the place's count,
    the lend as its file holds it, the open lend file with the log's line of the lend (None
    once the lend ended), and who lends it."""

    home: Path
    folder: Path
    lent: checks_lent.Lent
    lender: Lender
    held: checks_place.Held | None = None

    def began(self, stream: TextIOWrapper) -> Self:
        """Hold the lend file `stream` with the lend in it, and write the log's line of the
        lend: the place is free for the count."""
        stream.seek(0)
        stream.truncate()
        stream.write(msgspec.json.encode(self.lent).decode())
        stream.flush()
        slots = checks_gate.slots_of(self.home)
        line = checks_place.Logged(
            at=clock.of_seconds(self.lender.gauges.clock()),
            act="free",
            place=self.lent.place,
            held=checks_lent.counted(self.folder, slots).held,
            places=slots,
            kind="test" if self.folder.name == checks_place.TESTS else "landing",
            task=self.lender.task,
            repo=str(self.lender.repo),
            pid=self.lent.holder,
            lend="lend",
        )
        self.held = checks_place.Held(line=line, stream=stream)
        self.held.logged(self.home, line)
        return self

    def back(self, serial: TextIOWrapper) -> bool:
        """One look under the hold of `load.lock`: when the count admits the return, try to
        take the serial lock and end the lend at that one moment; whether it did."""
        with locks.held(self.home / checks_gate.LOCK):
            slots = checks_gate.slots_of(self.home)
            if not checks_lent.counted(self.folder, slots).admits(self.lent):
                return False
            if not locks.taken(serial):
                return False
            self.returned(slots)
        return True

    def ended(self) -> None:
        """End the lend when a stop ended the wait before its return, under the hold of
        `load.lock`."""
        if self.held is not None:
            with locks.held(self.home / checks_gate.LOCK):
                self.returned(checks_gate.slots_of(self.home))

    def returned(self, slots: int) -> None:
        """Give the place back to its holder, and write the log's line of the return, under the
        hold of `load.lock`: the place counts as held again."""
        held = self.held
        if held is None:
            return
        self.held = None
        held.stream.close()
        line = msgspec.structs.replace(
            held.line,
            at=clock.of_seconds(self.lender.gauges.clock()),
            act="take",
            held=checks_lent.counted(self.folder, slots).held,
            places=slots,
            lend="return",
        )
        held.logged(self.home, line)


def opened(folder: Path, lent: checks_lent.Lent) -> TextIOWrapper | None:
    """The lend file of the place of `lent` in `folder`, held; None when another wait holds
    it."""
    path = folder / checks_lent.FOLDER / f"{lent.place}{checks_lent.LOCK}"
    fence.inside_test_root(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = path.open("a+", encoding="utf-8")
    if locks.taken(stream):
        return stream
    stream.close()
    return None


def record_of(
    found: tuple[Path, int, int], lock: Path, lender: Lender
) -> checks_lent.Lent:
    """The lend of the place `found` (its folder, its number, its holder) by this process, for
    its wait for `lock`, begun now."""
    _, number, holder = found
    return checks_lent.Lent(
        pid=os.getpid(),
        place=number,
        holder=holder,
        lock=str(lock),
        since=lender.gauges.clock(),
    )


def lent(home: Path, lock: Path, lender: Lender) -> Lend | None:
    """Lend the place of the first of the lender's processes that holds one, under the hold of
    `load.lock`; None when none of them holds one, or another wait lends that place already."""
    kinds = (
        checks_place.folder_of(home, test=False),
        checks_place.folder_of(home, test=True),
    )
    with locks.held(home / checks_gate.LOCK):
        found = checks_lent.placed(kinds, lender.pids)
        if found is None:
            return None
        record = record_of(found, lock, lender)
        stream = opened(found[0], record)
        if stream is None:
            return None
        lend = Lend(home=home, folder=found[0], lent=record, lender=lender)
        return lend.began(stream)


def told(lend: Lend, edge: Literal["wait", "end"]) -> None:
    """The landing's journal hears of the wait for the serial lock, or of its end; a test run's
    own place tells none, as its wait says it on standard error."""
    lender = lend.lender
    if lender.state is None:
        return
    entry = checks_waits.serial_of(
        lender.task, edge, lender.gauges.clock(), lender.gauges.load(), lender.run
    )
    checks_waits.noted(lender.state, lender.task, entry)


def waited(serial: TextIOWrapper, lock: Path, lender: Lender | None) -> None:
    """Wait for the serial lock `lock`, open as `serial`, and hold it: lending the lender's
    place while it waits, when it may lend one, else blocking on the lock."""
    lend = None
    if lender is not None:
        lend = lent(folders.home_for_writing(os.environ), lock, lender)
    if lend is None:
        fcntl.flock(serial, fcntl.LOCK_EX)
        return
    with contextlib.ExitStack() as ending:
        ending.callback(lend.ended)
        told(lend, "wait")
        while not lend.back(serial):
            lend.lender.gauges.sleep(checks_gate.LOOK)
    told(lend, "end")
