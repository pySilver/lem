"""The weekly digest's record of one repository, `state/digest.json`: the Monday of the last
digest that went, that had no merge to tell or that the repository's first look marked done, its
moment, the Inbox's message, and the digest built and not yet received (`pending`); and, in the
server's memory, the step's last fault that its log has (`Said`), so that a fault that stays, a
record that does not read too, is in the log once and not at each look.

A new file, which no release before reads (the two-release rule of AGENTS.md). The digest goes in
two writes: the message is kept here before its send, and its Monday and moment are kept after the
Inbox's receipt; a send again of the kept message under the same key gets the first one back.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

import msgspec

from lem.addons.inbox.messages import Payload
from lem.kernel import files
from lem.kernel.errors import Fault
from lem.records.base import Day, Frozen, Moment

if TYPE_CHECKING:
    from pathlib import Path

RECORD = "digest.json"
LOCK = "digest.lock"


class Pending(Frozen, frozen=True, kw_only=True):
    """A digest built and not yet received: its Monday, its moment, which ends its window, and
    the message as it was built."""

    monday: Day
    at: Moment
    payload: Payload


class Digested(Frozen, frozen=True, kw_only=True):
    """The last digest of the repository: its Monday, its moment (the start of the next one's
    window), the Inbox's id of its message (None for a week with no merge and no wait past the
    owner's yes, and for the first look's Monday), and the digest that waits for its receipt."""

    monday: Day | None = None
    at: Moment | None = None
    message: str | None = None
    pending: Pending | None = None


@dataclass(slots=True)
class Said:
    """The last fault line of each state folder that this process's log has."""

    lines: dict[Path, str] = field(default_factory=dict)

    def new(self, state: Path, line: str | None) -> bool:
        """Keep `line` as the state folder's last fault (None: no fault now); whether it is a
        fault the log does not have yet."""
        before = self.lines.pop(state, None)
        if line is not None:
            self.lines[state] = line
        return line is not None and line != before


def read(state: Path) -> Digested:
    """The record of the state folder `state`, empty when there is none."""
    path = state / RECORD
    try:
        return msgspec.json.decode(path.read_bytes(), type=Digested)
    except FileNotFoundError:
        return Digested()
    except msgspec.DecodeError as error:
        raise Fault(f"the weekly digest's record {path} does not read") from error


def write(state: Path, digested: Digested) -> Digested:
    """Write the record whole."""
    files.write_whole(state / RECORD, msgspec.json.encode(digested))
    return digested
