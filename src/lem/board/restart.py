"""`lem serve restart`: the stop and the start of the board server in one serve lock.

It reads first its port and who serves there, as `ensure` does: a server of the release before
this one is left as it is, and `LEM_SERVE=off` starts nothing and ends nothing. Only then it takes
the serve lock and holds it over both steps, so that no `ensure` of another session starts a
server between the stop and the start: `stopping.stop_held` ends the server of this install,
and `ensure.held` starts a new one on the same port, or keeps one of another install as `ensure`
keeps it. With no server that runs, it starts one, as `ensure` does.
"""

from typing import TYPE_CHECKING

from lem.board import addresses, client, ensure, heard, lock, machine, stopping
from lem.kernel import paths

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.board.facts import Shown


def restart(environ: Mapping[str, str], folder: Path) -> Shown:
    """Stop the board server of this install and start it again, both in one serve lock, and
    say which serves now; the workspace of `folder` goes on its list."""
    home = paths.home(environ)
    port = machine.port_of(home, environ)
    found = addresses.alternate(home, environ, port) or client.ask(port, home)
    if isinstance(found, heard.Other):
        return ensure.shown(found, started=False)
    if environ.get("LEM_SERVE") == ensure.NO_START:
        said = "LEM_SERVE=off is set: no server starts and none ends"
        return ensure.shown(found, started=False, said=said)
    with lock.serve_lock(home):
        stopping.stop_held(home, environ)
        return ensure.held(home, environ, folder)
