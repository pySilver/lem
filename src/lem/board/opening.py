"""What a server opens at its start, besides its main socket: the tailnet door when the machine's
settings say `serve.tailscale = true`, with its own socket on 127.0.0.1 and its entry in
`tailscale serve`, and the machine's names in the board's addresses (`serve.listen` on `main`).
When Tailscale keeps the door shut (no CLI, a CLI that fails, a Mac it cannot open on), the server
starts with no door and says why in `serve.log`; a port it may not use still refuses the start.

A server started from a task's session leaves that session first (`detach_from_session` on
`main`): `lem session`, which its duties run, reads agterm's variables as its caller's place,
and the server is no part of any session.
"""

import os
import re
import sys
from typing import TYPE_CHECKING

from lem.board import install, machine, publish, start, tailnet, tailscale
from lem.board.door import Door
from lem.board.facts import Facts
from lem.kernel import clock, errors
from lem.settings.checked import serve_ports

if TYPE_CHECKING:
    import socket
    from collections.abc import Mapping, MutableMapping
    from pathlib import Path

# The variables of the session a server was started from: agterm's, its short names, a task's
# `LEM_TASK` (`serve.SESSION_VARIABLES` on `main`), and the plugin folder that session loaded,
# which would make the installed Lem refuse the server's own `lem` after an update (`handover.py`).
SESSION = re.compile(
    r"AGTERM_\w+|AGT_(SESSION_ID|SOCKET|WINDOW_ID)|LEM_TASK|(LEM|CLAUDE)_PLUGIN_ROOT"
)
# The refusals of Tailscale itself: no CLI, a CLI that fails, a Mac the door cannot open on.
SHUT = frozenset(("no-tailscale", "tailscale", "tailnet"))
LOOPBACK = frozenset(("127.0.0.1", "::1", "localhost"))


def detached(environ: MutableMapping[str, str]) -> None:
    """Drop the variables of the session the server was started from."""
    for name in tuple(filter(SESSION.fullmatch, environ)):
        environ.pop(name)


def login_now(cli: str, before: str) -> str:
    """The owner's login read again; the one before, with a line in the log, when the CLI
    does not answer."""
    try:
        return tailnet.facts(tailnet.status(cli))[1]
    except errors.Refusal as refused:
        sys.stderr.write(
            f"the door: the owner's login was not read again: {refused.why}\n"
        )
        return before


def checked_door_port(port: int, door: int, environ: Mapping[str, str]) -> int:
    """Both listeners need distinct ports that this home may use."""
    serve_ports(port, door)
    machine.guarded(port, environ)
    return machine.guarded(door, environ)


def tailnet_of(environ: Mapping[str, str]) -> tuple[str, str, str]:
    """The CLI, this Mac's name on the tailnet and the owner's login: the one check of whether
    the door can open, at `tailscale.WAIT`; refused with a code of SHUT when it cannot."""
    cli = tailscale.needed(environ)
    name, login = tailnet.facts(tailnet.status(cli))
    return cli, name, login


def door_shut(environ: Mapping[str, str]) -> bool:
    """Whether Tailscale keeps the door from opening now, by the check of `tailnet_of`."""
    try:
        tailnet_of(environ)
    except errors.Refusal as refused:
        if refused.code in SHUT:
            return True
        raise
    return False


def address_of(host: str, port: int) -> str:
    """The board's address on `host:port`."""
    authority = f"[{host}]" if ":" in host else host
    return f"http://{authority}:{port}/"


def shut_line(refused: errors.Refusal, host: str, port: int) -> str:
    """The line of `serve.log` for a start with no door: why, where the board serves, and the
    two ways to open the door again."""
    cause = refused.why.removeprefix(tailnet.CANNOT)
    where = "this Mac only, at" if host in LOOPBACK else "at"
    return (
        f"the door to the phone did not open: {cause}; the board serves {where} "
        f"{address_of(host, port)}. Once the owner connects Tailscale, the next lem serve "
        "ensure opens the door, or the owner runs lem serve door on."
    )


def door_of(
    home: Path, environ: MutableMapping[str, str], port: int, host: str
) -> Door | None:
    """The door the machine's settings open; None when they keep it closed, or when Tailscale
    keeps it shut, with a line in `serve.log`; refused when a port cannot serve it."""
    settings = machine.settings(home)
    if not settings.tailscale:
        return None
    door_port = checked_door_port(port, settings.tailscale_port, environ)
    try:
        cli, name, login = tailnet_of(environ)
    except errors.Refusal as refused:
        if refused.code not in SHUT:
            raise
        start.logged(home, shut_line(refused, host, port))
        return None
    return Door(
        name=name,
        port=door_port,
        owner=login,
        reread=lambda before: login_now(cli, before),
    )


def published(door: Door, environ: MutableMapping[str, str]) -> str:
    """The door's entry in `tailscale serve`: kept or published."""
    return publish.publish(tailscale.needed(environ), door.name, door.port)


def names(
    door: Door | None, environ: MutableMapping[str, str]
) -> tuple[str, tuple[str, ...]]:
    """The machine's name in the board's addresses and its other name."""
    found = tailnet.name_of(environ) if door is None else door.name
    return machine.names_of(found)


def facts_of(sock: socket.socket, host: str, home: Path, door: Door | None) -> Facts:
    """The facts of the server that serves `sock`, and the door when it is open."""
    port = sock.getsockname()[1]
    name, aliases = names(door, os.environ)
    return Facts(
        pid=os.getpid(),
        port=port,
        url=address_of(host, port),
        host=name,
        aliases=aliases,
        install=install.install_of(),
        home=str(home),
        door=None if door is None else door.port,
        tailnet=None if door is None else door.url(),
        started=clock.now(),
    )
