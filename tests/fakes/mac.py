"""`FakeMac`: the `Mac` port over the facts a test gives, the idle time and the lock, or a read
that failed; it counts its reads, so a case sees that a pass reads the Mac once, or not at all."""

from dataclasses import dataclass
from datetime import timedelta

from lem.ports.mac import Presence, Unread


@dataclass
class FakeMac:
    """This Mac as the test says it is: what each read gives, and how many reads ran."""

    said: Presence | Unread
    reads: int = 0

    def presence(self) -> Presence | Unread:
        self.reads += 1
        return self.said


def in_use() -> FakeMac:
    """A Mac the owner used a moment ago, its screen not locked."""
    return FakeMac(said=Presence(idle=timedelta(seconds=5)))
