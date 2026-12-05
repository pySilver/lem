"""What a word of a joined machine's reaches in one workspace of this machine's board server
(`busy_take.py`): its ports bound for the server's environment as the server's duties bind them,
with no session of its own, so that each task's live session is woken, and the owner's Inbox,
whose messages name no session, as the server's own, whatever session started the server."""

from typing import TYPE_CHECKING

from lem.app import binding
from lem.app.asks import inbox as inboxes
from lem.app.sessions.here import Here
from lem.app.tasks.alone_reach import Reach
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

# The variable that names a session to Plannotator in a shell that session started
# (`app/asks/inbox.py`).
SESSION_TAG = "PLANNOTATOR_SESSION_TAG"


def reach_of(home: Path, environ: Mapping[str, str], folder: Path) -> Reach:
    """What a word of a joined machine's reaches in the workspace of `folder`."""
    space = places.workspace(folder)
    ports = binding.bound_for(space.checkout, environ)
    here = Here(where=space, ports=ports, caller=None, home=home)
    return Reach(here=here, inbox=inboxes.bound(folder, unnamed(environ)))


def unnamed(environ: Mapping[str, str]) -> dict[str, str]:
    """The environment `environ` with no session named to Plannotator."""
    return {name: word for name, word in environ.items() if name != SESSION_TAG}
