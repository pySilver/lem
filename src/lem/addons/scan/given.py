"""A run's findings as `lem scan end --file` gives them, read from the file or from standard
input.

What the run read; each checkout it could not read whole, with why; and each finding: its cause
in a line, the proposal's area, move, body and place, the repository that owns the cause (a
checkout's path as `lem scan begin` printed it, or `lem`), its sessions (each a checkout's path
and a transcript's path that `begin` printed), the held findings it is the same cause as, the
filed or refuted cause it is, and for a refuted cause the fact its refutation did not know.
"""

from lem.addons.proposals.record import Area
from lem.records.base import Frozen

# The repository a finding names when its cause is in Lem itself.
LEM = "lem"
FORM = (
    '{"read": WHAT IT READ, "unread": [{"checkout", "why"}], "findings": [{"cause", "area", '
    '"move", "body", "where", "owner", "sessions": [{"checkout", "transcript"}], "same_as": '
    '[HELD NAME], "filed": {"checkout", "name"}, "new_fact"}]}'
)


class SessionGiven(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """A session of a finding: a checkout's path and a transcript's path."""

    checkout: str
    transcript: str


class CauseGiven(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """A cause the scan filed or the reviewer refuted: its checkout and its proposal's name."""

    checkout: str
    name: str


class FindingGiven(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """One finding as the run gives it."""

    cause: str
    area: Area
    move: str
    body: str
    where: str
    owner: str
    sessions: tuple[SessionGiven, ...]
    same_as: tuple[str, ...] = ()
    filed: CauseGiven | None = None
    new_fact: str | None = None


class UnreadGiven(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """A checkout the run could not read whole, and why."""

    checkout: str
    why: str


class EndGiven(Frozen, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The run as `--file` gives it."""

    read: str
    unread: tuple[UnreadGiven, ...] = ()
    findings: tuple[FindingGiven, ...] = ()
