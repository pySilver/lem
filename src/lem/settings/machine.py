"""This machine's file, `machine.toml` of Lem's home folder: what is true for the whole
machine, which no other file overrides (docs/settings.md).

One landing and one test run go at one time, two counts of the one number, the owner's pick of
2026-12-12: a run of Lem's own suite starts four workers, so one of each kind puts eight on the
ten cores of his Mac, where two of each put sixteen and the load climbed past 50
(`docs/plans/2026-12-12-fewer-test-runs-at-once.md`); 0 takes both counts away. The load decides
no start: `[load] start` loads and does nothing. Lem sets no number for a task's session's
compaction, and `[handoff]` loads and does nothing too. The board's ports are a pick of the proof
of concept, not a measurement. The correction queue is off unless the machine says yes.
"""

from typing import Annotated

import msgspec

from lem.settings.table import Table

LOAD_START = 40.0
LOAD_SLOTS = 1
PORT = 4536
DOOR_PORT = 4537
HANDOFF_TOKENS = 600_000
HIGHEST_PORT = 65535

type Port = Annotated[int, msgspec.Meta(ge=1, le=HIGHEST_PORT)]
# A machine's name on the tailnet: one DNS label, in lower case.
type Host = Annotated[
    str, msgspec.Meta(pattern="^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
]


class Load(Table, frozen=True, kw_only=True):
    """`[load]`: how many landings, and as many test runs again, go at one time on this machine
    (`slots`; 0, no count). The landings' count covers a landing's checks, the polish pass's
    check of the criteria when they name a test, and a sync's checks; the test runs' count
    covers `lem fence`, `lem serial` and `lem criteria red` (`app/landing/checks_place.py`).

    `start`, the load average under which a run started up to Lem 0.4.30, decides nothing now:
    a file that holds it still loads, with any number of 0 or more, Lem does not change it, and
    nothing reads it; `lem doctor` names it as a note (`cli/doctor/old_settings.py`). The next
    release may drop the key."""

    start: Annotated[
        float,
        msgspec.Meta(
            ge=0,
            description="load.start: a number of 0 or more, which Lem does not read",
        ),
    ] = LOAD_START
    slots: Annotated[
        int,
        msgspec.Meta(
            ge=0,
            description="load.slots: how many landings, and as many test runs again, go at "
            "one time, or 0 for no count (lem settings set load.slots N --machine)",
        ),
    ] = LOAD_SLOTS


class Serve(Table, frozen=True, kw_only=True):
    """`[serve]`: the board server's port, and the door for the owner's phone."""

    port: Annotated[
        Port, msgspec.Meta(description="serve.port: a port from 1 to 65535")
    ] = PORT
    tailscale: Annotated[
        bool, msgspec.Meta(description="serve.tailscale: true or false")
    ] = False
    tailscale_port: Annotated[
        Port, msgspec.Meta(description="serve.tailscale_port: a port from 1 to 65535")
    ] = DOOR_PORT


class Handoff(Table, frozen=True, kw_only=True):
    """`[handoff]` of the machine's file: the tokens past which a task's session compacted, up to
    Lem 0.4.27. Lem sets no compaction number now, and Claude Code compacts at its own. A file
    that holds the table still loads, with any number of 0 or more, Lem does not change it, and
    nothing reads it; `lem doctor` names it as a note (`cli/doctor/old_settings.py`). Release
    0.4.29 or later may drop the class and the table."""

    tokens: Annotated[
        int,
        msgspec.Meta(
            ge=0,
            description="handoff.tokens: a whole number, which Lem does not read",
        ),
    ] = HANDOFF_TOKENS


class Corrections(Table, frozen=True, kw_only=True):
    """`[corrections]`: whether the correction queue collects the owner's corrections."""

    collect: Annotated[
        bool,
        msgspec.Meta(
            description="corrections.collect: true or false "
            "(lem settings set corrections.collect yes --machine)"
        ),
    ] = False


class Machine(Table, frozen=True, kw_only=True):
    """`machine.toml` whole."""

    load: Load = Load()
    serve: Serve = Serve()
    peers: Annotated[
        dict[Host, Port],
        msgspec.Meta(
            description="peers.HOST: a machine's name on the tailnet, and its door's port"
        ),
    ] = msgspec.field(default_factory=dict)
    handoff: Handoff = Handoff()
    corrections: Corrections = Corrections()
