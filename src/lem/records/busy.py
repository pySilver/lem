"""The owner's word on every task of the machine, `busy.json` in Lem's home folder: "busy" (every
task goes alone) or "back" (each task that went alone only by it asks him again), its moment, and
the machine that heard it first (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`,
"How it works").

No file means no word: every task asks him. `owner.json`, which Lem 0.4.7 left on some machines,
is another file, and nothing reads it.
"""

from typing import Literal

from lem.records.base import Frozen, Moment

type Said = Literal["busy", "back"]


class Busy(Frozen, frozen=True, kw_only=True):
    """The owner's newest word on the machine: busy or back, when he said it, and the machine
    that heard it first."""

    word: Said
    at: Moment
    machine: str
