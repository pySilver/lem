"""What the owner's word reaches in one workspace: its ports, the session the command runs in,
and the owner's Inbox (`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, tasks 1 and
3).

Lem's board server takes his word from his Inbox in no session (`served`): the word wakes the
task's live session, and each message of the Inbox's it sends is filed under no session, as the
server's own, whatever session started the server.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.app import binding
from lem.app.asks import inbox as inboxes
from lem.app.sessions import here as heres
from lem.app.sessions.here import Here
from lem.kernel import paths
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.plannotator import Plannotator

# The variable that names a session to Plannotator in a shell that session started
# (`app/asks/inbox.py`).
SESSION_TAG = "PLANNOTATOR_SESSION_TAG"


@dataclass(frozen=True, kw_only=True, slots=True)
class Reach:
    """What a word reaches in one workspace: its ports and the session it runs in, and the
    owner's Inbox."""

    here: Here
    inbox: Plannotator


def bound(folder: Path, environ: Mapping[str, str]) -> Reach:
    """What a word reaches in the workspace `folder` is in, each port bound to its adapter."""
    return Reach(here=heres.bound(folder), inbox=inboxes.bound(folder, environ))


def unnamed(environ: Mapping[str, str]) -> dict[str, str]:
    """The environment `environ` with no variable that names a session to Plannotator."""
    plain = dict(environ)
    plain.pop(SESSION_TAG, None)
    return plain


def served(folder: Path, environ: Mapping[str, str]) -> Reach:
    """What a word Lem's board server takes from the Inbox reaches in the workspace `folder`
    is in: its ports with no caller, and the Inbox with no session named."""
    where = places.workspace(folder)
    here = Here(
        where=where,
        ports=binding.bound_for(where.checkout, environ),
        caller=None,
        home=paths.home(environ),
    )
    return Reach(here=here, inbox=inboxes.bound(folder, unnamed(environ)))
