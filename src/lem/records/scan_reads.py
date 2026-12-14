"""What `lem scan begin` printed for one run of the scan across repositories, which the claim
keeps (`scan_claim.py`) so that `lem scan end` takes only what was printed.

For each checkout of the machine's list it read: its name and path, its `since` and `until`, each
transcript of its task sessions changed since then, and its undecided proposals of the kind
`scan`. Then each checkout it could not read, the held findings of the kept records, and the
causes the scan filed, open or whose item waits, or that the reviewer refuted. A held finding
keeps the refuted cause it named with a new fact, so that a finding that names it files that
cause again with that fact.
"""

import msgspec

from lem.records.base import Frozen, Moment, Slug


class Spot(Frozen, frozen=True, kw_only=True):
    """One task session of a checkout: the checkout's path, the transcript's path, and the
    task it counts for."""

    checkout: str
    transcript: str
    task: Slug


class Transcript(Frozen, frozen=True, kw_only=True):
    """A transcript of a task session, changed since the checkout's `since`: its path, its
    task, and its Claude Code session id; for the owner's own session that shaped the task
    here, the part of it the scan reads, from `since` to `until` (null while the shape runs),
    since his own work before and after the shape is in the same file. Lem 0.4.29 reads past
    the two keys."""

    path: str
    task: Slug
    claude: str
    since: Moment | None = None
    until: Moment | None = None


class Checkout(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A checkout of the list that the run reads: its name and path, the interval it reads
    (`since` null for the first scan: all that its state folder keeps), its transcripts, and
    the names of its undecided proposals of the kind `scan`."""

    name: str
    path: str
    since: Moment | None
    until: Moment
    transcripts: tuple[Transcript, ...]
    undecided: tuple[str, ...]


class Unread(Frozen, frozen=True, kw_only=True):
    """A checkout of the list that a run did not read, or not whole, and why."""

    path: str
    why: str


class Cause(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A cause the scan filed, in the checkout that holds it: its proposal's name and move, and
    its item while that item waits, or the reviewer's reason when he refuted it; neither while
    it is open, waiting for the owner's pick in the scan's review."""

    checkout: str
    name: str
    move: str
    item_path: str | None = msgspec.field(name="item")
    reason: str | None


class Refuted(Frozen, frozen=True, kw_only=True):
    """A refuted cause that a finding named with a new fact: the checkout that holds it, its
    proposal's name, and the fact its refutation did not know."""

    checkout: str
    name: str
    fact: str


class Held(Frozen, frozen=True, kw_only=True):
    """A finding of a kept record that no proposal holds: its name (`scan DAY #N`), its cause,
    its sessions, and the refuted cause it named with a new fact, null when none."""

    name: str
    cause: str
    sessions: tuple[Spot, ...]
    refuted: Refuted | None = None
