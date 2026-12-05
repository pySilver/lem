"""The row of what reaches the owner's phone: the door of the board server on his tailnet.

The door's state is the machine's `[serve]` settings against the door the running server says it
opened in `serve.json`.
"""

from typing import TYPE_CHECKING

from lem.cli.doctor.board_rows import running
from lem.cli.doctor.machine_rows import settled
from lem.cli.doctor.row import OPTIONAL, Row

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

DOOR_USED_FOR = (
    "the board on the owner's phone through his tailnet: his own login only, never the "
    "open internet"
)


def door_row(look: Look) -> Row:
    """The door: off, on in the settings and open, or on and not opened by the server that
    runs. Optional: the board opens on this machine without it."""
    serve = settled(look).settings.serve
    if not serve.tailscale:
        return Row(
            name="board door",
            need=OPTIONAL,
            found=False,
            detail="the door is off: serve.tailscale is false on this machine",
            used_for=DOOR_USED_FOR,
            without_it="the board opens on this machine only; `lem serve door on` opens the "
            "door on the tailnet, one time",
            line="lem serve door on",
        )
    facts = running(look)
    opened = facts is not None and facts.door == serve.tailscale_port
    said = (
        "the server that runs opened it" if opened else "no server that runs opened it"
    )
    without = (
        "the phone reaches no board until `lem serve ensure` starts a server with the door, "
        "or `lem serve door off` closes it"
    )
    return Row(
        name="board door",
        need=OPTIONAL,
        found=opened,
        detail=f"the door is on, tailnet port {serve.tailscale_port}; {said}",
        used_for=DOOR_USED_FOR,
        without_it=None if opened else without,
        line="lem serve ensure",
    )
