"""`lem serve ensure`: one board server for this machine.

It reads first where its home folder is, its port and who serves there; then decides; and only
then takes the serve lock, reads the port again under it, and acts: a stop goes on the
connection that asked who serves. A server of another install that this one does not replace
(the release before this one always) is left as it is with every file of the home folder, and
the outcome says which install serves. A server whose install an update replaced
(`replaced.stale`) is replaced whatever its release. A server that refuses its stop while a merge
of it runs (`halt.WAITS`) is left as it is, and a line in `serve.log` says so: once its merges
end, it hands its board over by itself when an update replaced its install or the switch no longer
names it (`handover.py`), and else the next `lem serve ensure` replaces it. A server with no
door stays while Tailscale keeps the door the settings want shut. `LEM_SERVE=off` makes `ensure`
start nothing, end nothing and write nothing: a test sets it, and a test that starts a server on
purpose leaves it out for that one call.
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lem.board import (
    addresses,
    client,
    heard,
    install,
    lock,
    machine,
    start,
    workspaces,
)
from lem.board.facts import Facts, Shown
from lem.board.halt import WAITS, stopped
from lem.board.opening import door_shut
from lem.board.replaced import stale
from lem.kernel import paths
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from collections.abc import Mapping
    from http.client import HTTPConnection
    from pathlib import Path

NO_START = "off"
type Found = Facts | heard.Other | None


@dataclass(frozen=True)
class Wanted:
    """The door's port the settings want, None for no door, and whether Tailscale keeps that
    door shut now, by the check `held` runs once before any connection opens."""

    port: int | None = None
    shut: bool = False

    def differs(self, found: int | None) -> bool:
        """Whether a server with the door `found` serves another door than this one; one with
        no door while Tailscale keeps the wanted door shut serves no other."""
        if found is None and self.shut:
            return False
        return found != self.port


def shown(found: Found, *, started: bool, said: str | None = None) -> Shown:
    """What `ensure` prints of the server that runs, or of none."""
    if found is None:
        return Shown(running=False, started=False, said=said)
    if isinstance(found, heard.Other):
        return Shown(
            running=True,
            started=False,
            pid=found.pid,
            url=found.url,
            install=found.install,
            said=heard.which(found),
            another_install=True,
        )
    return Shown(
        running=True,
        started=started,
        pid=found.pid,
        url=found.url,
        host=found.host,
        tailnet=found.tailnet,
        install=found.install,
        said=said,
    )


def kept(found: Found, door: Wanted, *, moved: bool = False) -> Shown | None:
    """The outcome when the server that runs stays, else None: this install replaces it."""
    if found is None:
        return None
    if isinstance(found, heard.Other):
        return shown(found, started=False)
    if stale(found) is not None:
        return None
    mine = install.install_of()
    differ = moved or door.differs(found.door)
    if install.replaces(mine, found.install, settings_differ=differ):
        return None
    said = None if found.install == mine else "another install of Lem serves"
    return shown(found, started=False, said=said)


def rebound(
    home: Path,
    target: addresses.Address,
    door: Wanted,
    environ: Mapping[str, str],
) -> Shown | None:
    """Keep or stop a server of this home folder at another address."""
    named = addresses.recorded(home, environ)
    if named is None or named == target:
        return None
    port = named[1]
    with client.opened(port, named[0]) as connection:
        try:
            found = client.looked(connection, port, home)
        except heard.Unrelated:
            return None
        stays = kept(found, door, moved=port != target[1])
        if stays is not None:
            return stays
        if isinstance(found, Facts) and connection is not None:
            return halted(connection, port, found, home)
    return None


def halted(
    connection: HTTPConnection, port: int, found: Facts, home: Path
) -> Shown | None:
    """Stop the server `found`; while a merge of it runs, it stays: the outcome says so, and
    so does a line of `serve.log`."""
    try:
        stopped(connection, port, found)
    except Refusal as refusal:
        if refusal.code != WAITS:
            raise
        said = (
            f"{refusal.why}; it stays as it is until the merge ends, and the next "
            "`lem serve ensure` or its own hand-over replaces it then"
        )
        start.logged(home, f"lem serve ensure: {said}")
        return shown(found, started=False, said=said)
    return None


def held(home: Path, environ: Mapping[str, str], folder: Path) -> Shown:
    """Check both ports under the serve lock, before any server stops, and whether Tailscale
    keeps a wanted door shut: once, before any connection to a server opens, since a slow
    `tailscale status` on that connection would outlast the server's keep-alive."""
    settings = machine.settings(home)
    port = machine.guarded(settings.port, environ)
    door = Wanted()
    if settings.tailscale:
        door = Wanted(
            port=machine.guarded(settings.tailscale_port, environ),
            shut=door_shut(environ),
        )
    stays = kept(addresses.alternate(home, environ, port), door)
    if stays is not None:
        if not stays.another_install:
            workspaces.noted(home, folder)
        return stays
    return managed(home, environ, folder, port, door)


def managed(
    home: Path,
    environ: Mapping[str, str],
    folder: Path,
    port: int,
    door: Wanted,
) -> Shown:
    """After the ports check, keep or replace the server of this home folder."""
    with client.opened(port) as connection:
        found = client.looked(connection, port, home)
        stays = kept(found, door) or rebound(
            home, (client.LOOPBACK, port), door, environ
        )
        if stays is not None:
            if not stays.another_install:
                workspaces.noted(home, folder)
            return stays
        if isinstance(found, Facts) and connection is not None:
            waits = halted(connection, port, found, home)
            if waits is not None:
                workspaces.noted(home, folder)
                return waits
    facts = start.started(port, home, environ)
    workspaces.noted(home, folder)
    return shown(facts, started=True)


def ensure(environ: Mapping[str, str], folder: Path) -> Shown:
    """Make sure one board server runs for this machine, and say which; the workspace of
    `folder` goes on its list when this build's server serves."""
    home = paths.home(environ)
    port = machine.port_of(home, environ)
    found = addresses.alternate(home, environ, port) or client.ask(port, home)
    if isinstance(found, heard.Other):
        return shown(found, started=False)
    if environ.get("LEM_SERVE") == NO_START:
        said = "LEM_SERVE=off is set: no server starts and none ends"
        return shown(found, started=False, said=said)
    with lock.serve_lock(home):
        return held(home, environ, folder)
