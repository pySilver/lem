"""Who hears of a run's wait at the load gate (`checks_gate.py`): the task's journal, for a
landing's checks, which the owner and the board read; or one line on standard error, for a run
that `lem fence`, `lem serial`, `lem criteria red` or `lem land polish` holds, which its agent
reads in the command's output.

The gate tells a wait when why it waits or its place in the line changes, and after five minutes
of the same (`told_as`); a teller only says it.
"""

import dataclasses
import sys
from typing import TYPE_CHECKING, Protocol

from lem.app.landing import checks_waits
from lem.model.landing import checks_said

if TYPE_CHECKING:
    from pathlib import Path


class Teller(Protocol):
    """Says one wait of a run: why it waits, its place in the line from 1, and the moment in
    seconds of the epoch."""

    def told(self, wait: checks_said.Wait, position: int, now: float) -> None:
        """Say the wait."""


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Journal:
    """A landing's wait, written into its task's journal, tied to the run that waits."""

    state: Path
    slug: str
    run: str | None = None

    def told(self, wait: checks_said.Wait, position: int, now: float) -> None:
        """Write the wait into the journal."""
        entry = checks_waits.wait_of(wait, self.slug, position, now, run=self.run)
        checks_waits.noted(self.state, self.slug, entry)


@dataclasses.dataclass(frozen=True, kw_only=True, slots=True)
class Spoken:
    """A test run's wait, one line on standard error after the command's name, in the words its
    agent reads: "lem fence: waits for one of the 2 test runs to end; lem settings set load.slots
    N --machine changes the count on this computer only; it starts by itself when one ends; no
    run waits before this one"."""

    name: str = "lem fence"

    def told(self, wait: checks_said.Wait, position: int, now: float) -> None:
        """Write the line, at once; the line names no moment, as its agent reads it when it
        comes."""
        line = checks_said.fenced(wait, position)
        sys.stderr.write(f"{self.name}: {line}\n")
        sys.stderr.flush()


def told_as(wait: checks_said.Wait) -> tuple[object, ...]:
    """What makes a wait another one: why it waits (a place and how many are held, or the turn
    behind the first in the line, and why it goes first), and the repositories that did not
    read; not the load, which changes at each look and decides nothing."""
    first = (wait.behind, wait.behind_repo, wait.why)
    return (wait.held, *first, wait.unread)
