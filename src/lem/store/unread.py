"""A task's record that this release cannot read, what its body still shows of the release its
task began on and the revision it is at, and the refusal of a command that needs it (the owner's
ruling of 2026-12-08, "The task runs on": the task's own session repairs the record).

`Unread` is a `Fault`, so that each scan that catches a fault around the read of a record keeps
what it does (`store/survey.py`, `app/tasks/parts.py`); the read of one named task for a command
turns it into the refusal `record-unread` (`store/tasks.py`, `read`), and the repair takes it from
there (`app/tasks/repair.py`).

Every write of Lem puts `schema`, `release` and `revision` first in the body, and always
(`records/record.py`: the field order of `Record`, and `omit_defaults=False`), so a body cut off
after them still shows them at its start when its JSON does not parse.
"""

import re
from typing import TYPE_CHECKING

import msgspec

from lem.kernel.errors import Fault, Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

# The refusal of a command whose task's record does not read.
CODE = "record-unread"
# The way on from a record that does not read: the task's own session takes it, by the stage of
# the release that runs now, since a session that an older release opened may have lost the
# folder of its own texts at the update.
REPAIR = (
    "the task's own session repairs it, by skills/lem/stages/record.md under the root that "
    "lem version prints: lem task repair {slug} --file FILE --why WHY; for a task with no "
    "session, lem session open {slug} --why record opens one"
)
# The start of a body that Lem wrote: its form, its release and its revision, in that order,
# which a closing brace makes one JSON object.
START = re.compile(
    rb'\A\s*\{\s*"schema"\s*:\s*\d+\s*,\s*"release"\s*:\s*"\d+(?:\.\d+)*"\s*,'
    rb'\s*"revision"\s*:\s*\d+'
)


class Identity(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """What a body shows of its record: its form, the release its task began on, and its
    revision."""

    schema: int
    release: str
    revision: int


class Unread(Fault):
    """A body that does not decode as a record of this release: its path, the release its
    body shows when it shows one, and msgspec's words."""

    def __init__(self, path: Path, began: str | None, said: str) -> None:
        """Keep the parts of the fault."""
        named = f" (began on Lem {began})" if began else ""
        super().__init__(f"{path}{named} is no task record of this Lem: {said}")
        self.path = path
        self.began = began
        self.said = said


def identity(body: bytes) -> Identity | None:
    """The form, the release and the revision a body shows: from its JSON when it parses, else
    from its start; None when it does not show all three."""
    try:
        return msgspec.json.decode(body, type=Identity)
    except msgspec.ValidationError:
        return None
    except msgspec.DecodeError:
        return started(body)


def started(body: bytes) -> Identity | None:
    """The form, the release and the revision at the start of a body whose JSON does not
    parse; None when its start does not show all three."""
    found = START.match(body)
    if found is None:
        return None
    closed = b"".join((found[0], b"}"))
    return msgspec.json.decode(closed, type=Identity)


def began(body: bytes) -> str | None:
    """The release a body shows its task began on, when it shows its identity."""
    shown = identity(body)
    return shown.release if shown else None


def refusal(slug: str, error: Unread) -> Refusal:
    """The refusal of a command whose task's record does not read: the file, the release the
    task began on when its body shows it, and msgspec's own words; its fix is the repair by
    the task's own session."""
    began = f", which began on Lem {error.began}," if error.began else ""
    return Refusal(
        CODE,
        f"Lem cannot read the record of {slug}, {error.path}{began} and changes nothing: "
        f"{error.said}",
        REPAIR.format(slug=slug),
    )
