"""What Lem did to a task's sessions: an open, a close, a wake, a stop the guard put on record, a
turn it saw after a status message it sent while it could not read the session, a wake for the
owner's word that the terminal did not take, which only Lem 0.4.26 wrote, and a try of the plan
limit's wake line.

A stand-in for entries of the task's journal (`main`'s `session.open`, `session.close`,
`session.wake`, `session.stopped`, `session.worked`), which `records/` does not have yet:
`notes/sessions.md` asks for them, and until then each act is one framed line of the task
folder's `session-acts.jsonl` (`app/sessions/log.py`). Each names the agterm session.

An open with the `why` HERE names the owner's own session, where he typed `/lem new` and answered
`here`: the task's session while its shape runs, and his again after it. Its `pane` names the pane
the shape runs in, and its `pane_id` that pane's stable token (agterm's `AGTERM_PANE_ID`), which
follows the terminal when agterm promotes a split or swaps the panes; Lem 0.4.29 reads past both
keys, and an open with no pane runs in the left pane.
"""

from typing import Literal

from lem.ports.terminal import Side
from lem.records.base import Moment, Tagged

type CloseWhy = Literal["handoff", "ended", "owner"]
# `lifted` is the board's wake after a newer Lem lifted a task's hold of a release
# (`board/duties/lifted.py`): the reader of Lem 0.4.29 does not decode a wake of that why and
# skips its line (`log.read`), as it skips any line it cannot decode. `update` is the board's wake
# of a session whose hand-over after an update the wait for the plan limit refused, once the wait
# ends (`board/duties/handovers.py`); the reader of Lem 0.4.32 decodes no wake of that why and
# skips its line the same way.
type WakeWhy = Literal[
    "merged",
    "conflict",
    "refused",
    "queue",
    "sync",
    "owner",
    "inbox",
    "status",
    "replaced",
    "lifted",
    "update",
]
# The `why` of the open of the owner's own session for a task's shape (`lem session open SLUG
# --why here`).
HERE = "here"


class Open(Tagged, tag="open", frozen=True, kw_only=True):
    """A session Lem opened for the task, or the owner's own session it took for the task's
    shape (`why` HERE): its name, the phase it opened in, why, the workspace of agterm it went
    into, and the pane of it the task's agent runs in."""

    at: Moment
    session: str
    name: str
    phase: str
    why: str
    workspace: str | None = None
    after_end: bool = False
    pane: Side = "left"
    pane_id: str | None = None


class Close(Tagged, tag="close", frozen=True, kw_only=True):
    """A session of the task that Lem closed, or found gone, and why."""

    at: Moment
    session: str
    why: CloseWhy


class Wake(Tagged, tag="wake", frozen=True, kw_only=True):
    """A line `lem: SLUG WHY` that Lem sent to the session; the pull request's head it was
    for, or for `sync` the commit of origin's base the feature is to take in; the commit of
    origin's base a wake of the merge line was for (`base`), so that the board server wakes
    a task once for each base, also after it starts again; and whether the session's signs
    did not read when the guard sent it (`unread`)."""

    at: Moment
    session: str
    why: WakeWhy
    head: str | None = None
    base: str | None = None
    unread: bool = False
    after_end: bool = False


class Stopped(Tagged, tag="stopped", frozen=True, kw_only=True):
    """The guard's stop: the session showed no sign of work after its status message (and
    its restart), so the task waits for the owner; `unread` when its signs did not read."""

    at: Moment
    session: str
    unread: bool = False


class Worked(Tagged, tag="worked", frozen=True, kw_only=True):
    """A turn of the session, at `turn`, that a look which read its signs saw after a status
    message Lem sent while it could not read them."""

    at: Moment
    session: str
    turn: Moment


class Missed(Tagged, tag="missed", frozen=True, kw_only=True):
    """A wake of the task's live session for the owner's word ("go alone", "with me") that the
    terminal did not take: the session, why (`owner`), and the terminal's words. Lem 0.4.26 and
    0.4.27 wrote it and their board server woke the session again; this release writes none and
    wakes nothing for it, and reads such a line so that a file of acts of those releases still
    reads (0.4.29 or later may drop it). The reader of Lem 0.4.24 skips a line of this kind."""

    at: Moment
    session: str
    why: WakeWhy
    said: str


class Tried(Tagged, tag="tried", frozen=True, kw_only=True):
    """A try of the wake line `lem: SLUG limit` in the task's session, which waited for the plan
    limit since the moment of its 429 (`limit`, None when that time did not read): written before
    the line is sent, so that a send agterm refuses, or one held back while the line of an
    earlier try still waits in the session's mailbox, is still a try on record. It is no work of
    the session and no open (`app/sessions/limit_step.py`). The reader of Lem 0.4.29 skips a
    line of this kind and reads every other line of the file."""

    at: Moment
    session: str
    limit: Moment | None = None


type Act = Open | Close | Wake | Stopped | Worked | Missed | Tried
