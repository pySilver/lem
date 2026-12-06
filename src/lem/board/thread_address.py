"""The board's own address of a task's thread in the owner's Inbox, `BOARD/inbox/SLUG`, for the
line a command says when a question of the task goes to the Inbox only
(`model/owner/inbox_line.py`). The board answers it with a redirect to the thread
(`board/thread.py`).

It reads `serve.json` and the list of workspaces, and starts no server: the line is written
when the wait begins, and a command that records a breaker or a block does not wait for a
server to start. With no server that runs, or a workspace the list lacks, there is no address.
"""

from typing import TYPE_CHECKING
from urllib.parse import quote

from lem.board import serve_file, workspaces
from lem.kernel import paths

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


def address(environ: Mapping[str, str], checkout: Path, slug: str) -> str | None:
    """The address at this machine of the thread of task `slug` of the workspace whose main
    checkout is `checkout`, or None."""
    home = paths.home(environ)
    facts = serve_file.read(home)
    if facts is None:
        return None
    name = name_of(home, facts.host, checkout)
    if name is None:
        return None
    parts = (
        facts.url.rstrip("/"),
        *(quote(part, safe="") for part in (facts.host, name)),
    )
    return "/".join((*parts, "inbox", quote(slug, safe="")))


def name_of(home: Path, host: str, checkout: Path) -> str | None:
    """The name of the workspace of `checkout` in the board's addresses, or None while the
    list lacks it."""
    path = str(checkout.resolve())
    named = workspaces.named(workspaces.listed(home), host)
    return next((name for name, at in named if at == path), None)
