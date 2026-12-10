"""`FakeMac`: the `Mac` port over the facts a test gives, the idle time and the lock, or a read
that failed; it counts its reads, so a case sees that a pass reads the Mac once, or not at all.

It names the port's values only for the type checker, so that a case of the move step that runs
on a commit before the port fails at the import of the step it tests, not here."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from lem.ports.mac import Presence, Unread


@dataclass
class FakeMac:
    """This Mac as the test says it is: what each read gives, and how many reads ran."""

    said: Presence | Unread
    reads: int = 0

    def presence(self) -> Presence | Unread:
        self.reads += 1
        return self.said
